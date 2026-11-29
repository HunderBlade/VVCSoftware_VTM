"""
Training script for VVC Fast QTMT CU Partitioning using Machine Learning.
Features: 16 domain-specific video texture, gradient, and QP features.
Cleaning: Filters corrupted out-of-range pixels (<0 or >1023), restricts to
          sub-CTU domain (16<=w,h<=32), and performs QP-stratified reservoir
          sampling across all 4 CTC QPs [22, 27, 32, 37].
Output:   Evaluation metrics, .joblib reference models, and zero-dependency
          C++ inference header (CuSplitPredictor.h) exporting a 12-tree
          RandomForest binary early-termination ensemble + simplified 6-class tree.
"""

import os
import time
import math
import random
import argparse
import numpy as np
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(ROOT_DIR, "data", "vvc_cu_dataset.csv")
MODEL_DIR = os.path.join(ROOT_DIR, "data", "models")
CPP_HEADER_PATH = os.path.join(ROOT_DIR, "source", "Lib", "EncoderLib", "CuSplitPredictor.h")

VALID_QPS = (22, 27, 32, 37)
VALID_DIMS = (16, 32)
TARGET_PER_QP = 20000
RESERVOIR_PER_QP = int(TARGET_PER_QP * 1.15)  # extra buffer before pixel validation

FEATURE_NAMES = [
    "width", "height", "qp",
    "log2_w", "log2_h", "aspect_ratio",
    "mean_val", "var_val", "std_val",
    "mean_gx", "mean_gy", "grad_ratio", "total_grad",
    "diff_horz", "diff_vert", "quad_var"
]

LABEL_NAMES = ["NO_SPLIT", "QT", "BTH", "BTV", "TTH", "TTV"]


def extract_features_from_array(w, h, qp, arr):
    """Extract 16 features matching C++ CuPredictor::extractFeatures."""
    log2_w = math.log2(w)
    log2_h = math.log2(h)
    aspect_ratio = float(w) / float(h)

    mean_val = float(np.mean(arr))
    var_val = float(np.var(arr))
    std_val = math.sqrt(max(0.0, var_val))

    gx = np.abs(arr[:, 1:] - arr[:, :-1])
    mean_gx = float(np.mean(gx)) if gx.size > 0 else 0.0

    gy = np.abs(arr[1:, :] - arr[:-1, :])
    mean_gy = float(np.mean(gy)) if gy.size > 0 else 0.0

    grad_ratio = (mean_gx + 1e-4) / (mean_gy + 1e-4)
    total_grad = mean_gx + mean_gy

    h_half = h // 2
    w_half = w // 2

    top_half_mean = float(np.mean(arr[:h_half, :]))
    bot_half_mean = float(np.mean(arr[h_half:, :]))
    left_half_mean = float(np.mean(arr[:, :w_half]))
    right_half_mean = float(np.mean(arr[:, w_half:]))

    diff_horz = abs(top_half_mean - bot_half_mean)
    diff_vert = abs(left_half_mean - right_half_mean)

    q1 = float(np.mean(arr[:h_half, :w_half]))
    q2 = float(np.mean(arr[:h_half, w_half:]))
    q3 = float(np.mean(arr[h_half:, :w_half]))
    q4 = float(np.mean(arr[h_half:, w_half:]))
    quad_var = float(np.var([q1, q2, q3, q4]))

    return [
        float(w), float(h), float(qp),
        log2_w, log2_h, aspect_ratio,
        mean_val, var_val, std_val,
        mean_gx, mean_gy, grad_ratio, total_grad,
        diff_horz, diff_vert, quad_var
    ]


def load_and_preprocess_dataset(dataset_path, per_qp=TARGET_PER_QP, random_state=42):
    print(f"Streaming and cleaning dataset from: {dataset_path}")
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"File not found: {dataset_path}")

    rng = random.Random(random_state)
    reservoirs = {q: [] for q in VALID_QPS}
    seen_per_qp = {q: 0 for q in VALID_QPS}

    total_lines = 0
    skipped_meta = 0
    skipped_neg = 0

    with open(dataset_path, "r") as f:
        for line in f:
            total_lines += 1
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 5:
                skipped_meta += 1
                continue
            if len(parts) >= 6:
                seq_name = parts[0].strip()
                try:
                    w = int(parts[1])
                    h = int(parts[2])
                    qp = int(parts[3])
                    split = int(parts[4])
                except ValueError:
                    skipped_meta += 1
                    continue
                pix_raw = parts[5].strip()
            else:
                seq_name = "unknown"
                try:
                    w = int(parts[0])
                    h = int(parts[1])
                    qp = int(parts[2])
                    split = int(parts[3])
                except ValueError:
                    skipped_meta += 1
                    continue
                pix_raw = parts[4].strip()

            if qp not in VALID_QPS or w not in VALID_DIMS or h not in VALID_DIMS or split < 0 or split > 5:
                skipped_meta += 1
                continue

            # Fast reject negative heap-garbage values before sampling
            if "-" in pix_raw:
                skipped_neg += 1
                continue

            seen_per_qp[qp] += 1
            n_seen = seen_per_qp[qp]
            res = reservoirs[qp]
            item = (seq_name, w, h, qp, split, pix_raw)
            if len(res) < RESERVOIR_PER_QP:
                res.append(item)
            else:
                j = rng.randint(0, n_seen - 1)
                if j < RESERVOIR_PER_QP:
                    res[j] = item

    print(f"Scanned {total_lines:,} lines | skipped_meta={skipped_meta:,} | skipped_negative_pixels={skipped_neg:,}")
    print(f"Eligible sub-CTU (16/32) counts per QP: {seen_per_qp}")

    features_list = []
    labels_list = []
    groups_list = []
    skipped_corrupt = 0
    kept_per_qp = {q: 0 for q in VALID_QPS}

    for qp in VALID_QPS:
        res = reservoirs[qp]
        rng.shuffle(res)
        for seq_name, w, h, q_val, split, pix_raw in res:
            if kept_per_qp[qp] >= per_qp:
                break
            arr_1d = np.fromstring(pix_raw, dtype=np.int32, sep=" ")
            if arr_1d.size != w * h:
                skipped_corrupt += 1
                continue
            if int(arr_1d.min()) < 0 or int(arr_1d.max()) > 1023:
                skipped_corrupt += 1
                continue
            arr = arr_1d.astype(np.float32).reshape((h, w))
            features_list.append(extract_features_from_array(w, h, q_val, arr))
            labels_list.append(split)
            groups_list.append(seq_name)
            kept_per_qp[qp] += 1

    print(f"Clean balanced samples kept per QP: {kept_per_qp} (rejected {skipped_corrupt} corrupt/out-of-range rows)")
    X = np.array(features_list, dtype=np.float32)
    y = np.array(labels_list, dtype=np.int64)
    groups = np.array(groups_list)
    return X, y, groups


def select_nosplit_threshold(probs_nosplit, y_test_bin):
    """
    y_test_bin: 1 = NO_SPLIT, 0 = SPLIT.
    Pick the lowest probability threshold that keeps SPLIT recall >= 0.95
    and NO_SPLIT precision >= 0.82 so compression loss stays bounded.
    """
    best_thresh = 0.75
    print("\nThreshold sweep on Test Set (1=NO_SPLIT, 0=SPLIT):")
    print("  Thresh | SPLIT Recall | NO_SPLIT Prec | NO_SPLIT Recall | Pred NO_SPLIT %")
    found = False
    for thresh in [0.50, 0.55, 0.60, 0.65, 0.68, 0.70, 0.72, 0.75, 0.78, 0.80, 0.85]:
        pred_nosplit = (probs_nosplit >= thresh).astype(np.int64)
        tp_ns = int(np.sum((pred_nosplit == 1) & (y_test_bin == 1)))
        fp_ns = int(np.sum((pred_nosplit == 1) & (y_test_bin == 0)))
        fn_ns = int(np.sum((pred_nosplit == 0) & (y_test_bin == 1)))
        tn_ns = int(np.sum((pred_nosplit == 0) & (y_test_bin == 0)))

        split_recall = tn_ns / max(1, tn_ns + fp_ns)
        ns_prec = tp_ns / max(1, tp_ns + fp_ns)
        ns_rec = tp_ns / max(1, tp_ns + fn_ns)
        pred_rate = float(np.mean(pred_nosplit)) * 100.0
        print(f"   {thresh:4.2f}  |    {split_recall*100:5.2f}%    |    {ns_prec*100:5.2f}%     |     {ns_rec*100:5.2f}%      |     {pred_rate:5.2f}%")

        if not found and split_recall >= 0.95 and ns_prec >= 0.82:
            best_thresh = thresh
            found = True
    print(f"Selected NO_SPLIT_PROB_THRESHOLD = {best_thresh:.2f}")
    return best_thresh


def train_models(X, y, groups=None):
    print("\n" + "=" * 65)
    print("Training Clean 4-QP Fast QTMT CU Partitioning Models")
    print("=" * 65)

    unique_groups = np.unique(groups) if groups is not None else np.array(["unknown"])
    if groups is not None and len(unique_groups) >= 5:
        gss1 = GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=42)
        train_idx, val_test_idx = next(gss1.split(X, y, groups))
        X_train, y_train = X[train_idx], y[train_idx]
        X_vt, y_vt, g_vt = X[val_test_idx], y[val_test_idx], groups[val_test_idx]
        gss2 = GroupShuffleSplit(n_splits=1, test_size=0.50, random_state=42)
        val_rel, test_rel = next(gss2.split(X_vt, y_vt, g_vt))
        X_val, y_val = X_vt[val_rel], y_vt[val_rel]
        X_test, y_test = X_vt[test_rel], y_vt[test_rel]
        print(f"Sequence-level split ({len(unique_groups)} seqs): Train={len(np.unique(groups[train_idx]))} seqs ({X_train.shape[0]:,}), Val={len(np.unique(g_vt[val_rel]))} seqs ({X_val.shape[0]:,}), Test={len(np.unique(g_vt[test_rel]))} seqs ({X_test.shape[0]:,})")
    else:
        strat_key = y * 100 + X[:, 2].astype(np.int64)
        X_train, X_vt, y_train, y_vt = train_test_split(
            X, y, test_size=0.30, random_state=42, stratify=strat_key
        )
        strat_vt = y_vt * 100 + X_vt[:, 2].astype(np.int64)
        X_val, X_test, y_val, y_test = train_test_split(
            X_vt, y_vt, test_size=0.50, random_state=42, stratify=strat_vt
        )
        print(f"Stratified 70/15/15 split: Train={X_train.shape[0]:,} | Val={X_val.shape[0]:,} | Test={X_test.shape[0]:,}")

    # Binary target: 1 = NO_SPLIT (safe to early terminate), 0 = SPLIT
    y_train_nosplit = (y_train == 0).astype(np.int64)
    y_val_nosplit = (y_val == 0).astype(np.int64)
    y_test_nosplit = (y_test == 0).astype(np.int64)

    # 1. Exported Binary Early-Termination RandomForest (12 compact trees, depth 6)
    print("\n--- Phase 1: Training Exported Binary RandomForest (12 trees, max_depth=6) ---")
    t0 = time.time()
    clf_rf_bin = RandomForestClassifier(
        n_estimators=12,
        max_depth=6,
        min_samples_leaf=30,
        random_state=42,
        n_jobs=-1,
    )
    clf_rf_bin.fit(X_train, y_train_nosplit)
    t_rf = time.time() - t0
    probs_val_ns = clf_rf_bin.predict_proba(X_val)[:, 1]
    probs_ns = clf_rf_bin.predict_proba(X_test)[:, 1]
    acc_rf = accuracy_score(y_test_nosplit, (probs_ns >= 0.5).astype(np.int64))
    print(f"Binary RF Accuracy on Test (@0.50): {acc_rf * 100:.2f}% (Trained in {t_rf:.2f}s)")
    print("Top Feature Importances:")
    for name, imp in sorted(zip(FEATURE_NAMES, clf_rf_bin.feature_importances_), key=lambda x: -x[1])[:8]:
        print(f"  {name:14s}: {imp:.4f}")
    qp_imp = clf_rf_bin.feature_importances_[FEATURE_NAMES.index("qp")]
    print(f"  qp importance : {qp_imp:.4f}")

    best_thresh = select_nosplit_threshold(probs_val_ns, y_val_nosplit)
    print("Held-out Test Set Evaluation at selected threshold:")
    print(classification_report(
        y_test_nosplit,
        (probs_ns >= best_thresh).astype(np.int64),
        target_names=["SPLIT", "NO_SPLIT"],
    ))

    # 2. Compact 6-Class Decision Tree for predictSplitMode() compatibility
    print("\n--- Phase 2: Training Exported 6-Class DecisionTree (max_depth=7) ---")
    clf_tree = DecisionTreeClassifier(max_depth=7, min_samples_leaf=30, random_state=42)
    clf_tree.fit(X_train, y_train)
    acc_tree = accuracy_score(y_test, clf_tree.predict(X_test))
    print(f"6-Class DecisionTree Accuracy: {acc_tree * 100:.2f}%")

    # 3. Reference HistGradientBoosting models saved as .joblib
    print("\n--- Phase 3: Training Reference HistGradientBoosting Models ---")
    clf_bin_hgb = HistGradientBoostingClassifier(max_iter=80, max_leaf_nodes=31, random_state=42)
    clf_bin_hgb.fit(X_train, y_train_nosplit)
    print(f"Reference HGB Binary Accuracy: {accuracy_score(y_test_nosplit, clf_bin_hgb.predict(X_test)) * 100:.2f}%")

    clf_multi_hgb = HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=31, random_state=42)
    clf_multi_hgb.fit(X_train, y_train)
    print(f"Reference HGB 6-Class Accuracy: {accuracy_score(y_test, clf_multi_hgb.predict(X_test)) * 100:.2f}%")

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(clf_rf_bin, os.path.join(MODEL_DIR, "cu_early_split_model.joblib"))
    joblib.dump(clf_multi_hgb, os.path.join(MODEL_DIR, "cu_qtmt_multiclass_model.joblib"))
    print(f"Models saved to {MODEL_DIR}")

    return clf_rf_bin, best_thresh, clf_tree


def _emit_class_tree_body(tree_clf):
    tree = tree_clf.tree_

    def recurse(node, depth):
        indent = "  " * depth
        if tree.children_left[node] == -1:
            pred_class = int(np.argmax(tree.value[node][0]))
            return (True, pred_class, f"{indent}return {pred_class}; // mode: {LABEL_NAMES[pred_class]}\n")
        left_leaf, left_val, left_code = recurse(tree.children_left[node], depth + 1)
        right_leaf, right_val, right_code = recurse(tree.children_right[node], depth + 1)
        # Collapse dead branches where both sides return the same constant class
        if left_leaf and right_leaf and left_val == right_val:
            return (True, left_val, f"{indent}return {left_val}; // mode: {LABEL_NAMES[left_val]}\n")
        feat_name = FEATURE_NAMES[tree.feature[node]]
        threshold = tree.threshold[node]
        code = (
            f"{indent}if (f.{feat_name} <= {threshold:.5f}f)\n"
            f"{indent}{{\n{left_code}{indent}}}\n"
            f"{indent}else\n"
            f"{indent}{{\n{right_code}{indent}}}\n"
        )
        return (False, None, code)

    return recurse(0, 1)[2]


def _emit_prob_tree_body(est):
    tree = est.tree_

    def recurse(node, depth):
        indent = "  " * depth
        if tree.children_left[node] == -1:
            counts = tree.value[node][0]
            total = float(np.sum(counts))
            prob_ns = float(counts[1] / total) if (len(counts) > 1 and total > 0.0) else 0.0
            return (True, prob_ns, f"{indent}return {prob_ns:.5f}f;\n")
        left_leaf, left_val, left_code = recurse(tree.children_left[node], depth + 1)
        right_leaf, right_val, right_code = recurse(tree.children_right[node], depth + 1)
        if left_leaf and right_leaf and abs(left_val - right_val) < 1e-5:
            return (True, left_val, f"{indent}return {left_val:.5f}f;\n")
        feat_name = FEATURE_NAMES[tree.feature[node]]
        threshold = tree.threshold[node]
        code = (
            f"{indent}if (f.{feat_name} <= {threshold:.5f}f)\n"
            f"{indent}{{\n{left_code}{indent}}}\n"
            f"{indent}else\n"
            f"{indent}{{\n{right_code}{indent}}}\n"
        )
        return (False, None, code)

    return recurse(0, 1)[2]


def generate_cpp_header(rf_bin, nosplit_thresh, tree_multi, output_path):
    """Export 12-tree RandomForest NO_SPLIT ensemble + 6-class tree to header-only C++."""
    tree_funcs = []
    call_terms = []
    for idx, est in enumerate(rf_bin.estimators_):
        body = _emit_prob_tree_body(est)
        tree_funcs.append(f"inline float predictNoSplitTree_{idx}(const CuFeatures& f)\n{{\n{body}}}\n")
        call_terms.append(f"predictNoSplitTree_{idx}(f)")

    n_trees = len(rf_bin.estimators_)
    sum_expr = " +\n    ".join(call_terms)
    multi_body = _emit_class_tree_body(tree_multi)

    cpp_content = f"""#pragma once
// ==============================================================================
// VVC FAST QTMT CU PARTITIONING PREDICTOR (AUTO-GENERATED MACHINE LEARNING MODEL)
// Clean 4-QP Balanced Model (QP 22, 27, 32, 37) with 12-Tree Binary RandomForest
// Early-Termination Ensemble + 6-Class Decision Tree. Zero external dependencies.
// ==============================================================================

#include <cmath>
#include <cstdint>
#include <algorithm>

namespace CuPredictor {{

static constexpr float NO_SPLIT_PROB_THRESHOLD = {nosplit_thresh:.2f}f;

enum SplitMode {{
  MODE_NO_SPLIT = 0,
  MODE_QT_SPLIT = 1,
  MODE_BTH_SPLIT = 2,
  MODE_BTV_SPLIT = 3,
  MODE_TTH_SPLIT = 4,
  MODE_TTV_SPLIT = 5
}};

struct CuFeatures {{
  float width;
  float height;
  float qp;
  float log2_w;
  float log2_h;
  float aspect_ratio;
  float mean_val;
  float var_val;
  float std_val;
  float mean_gx;
  float mean_gy;
  float grad_ratio;
  float total_grad;
  float diff_horz;
  float diff_vert;
  float quad_var;
}};

// Trích xuất 16 đặc trưng trực tiếp từ bộ đệm điểm ảnh Luma C++
inline CuFeatures extractFeatures(const int16_t* src, ptrdiff_t stride, int width, int height, int qp)
{{
  CuFeatures f;
  f.width = (float)width;
  f.height = (float)height;
  f.qp = (float)qp;
  f.log2_w = std::log2(f.width);
  f.log2_h = std::log2(f.height);
  f.aspect_ratio = f.width / f.height;

  double sum = 0.0, sumSq = 0.0;
  double sumGx = 0.0, sumGy = 0.0;
  int gxCount = 0, gyCount = 0;

  int hHalf = height / 2;
  int wHalf = width / 2;
  double sumQ1 = 0, sumQ2 = 0, sumQ3 = 0, sumQ4 = 0;
  int qCount = hHalf * wHalf;

  for (int y = 0; y < height; y++)
  {{
    const int16_t* row = src + y * stride;
    const int16_t* rowNext = (y < height - 1) ? (src + (y + 1) * stride) : nullptr;

    for (int x = 0; x < width; x++)
    {{
      int val = (int)row[x];
      sum += val;
      sumSq += (double)val * val;

      if (x < width - 1)
      {{
        sumGx += std::abs(val - (int)row[x + 1]);
        gxCount++;
      }}
      if (rowNext)
      {{
        sumGy += std::abs(val - (int)rowNext[x]);
        gyCount++;
      }}

      if (y < hHalf)
      {{
        if (x < wHalf) sumQ1 += val;
        else sumQ2 += val;
      }}
      else
      {{
        if (x < wHalf) sumQ3 += val;
        else sumQ4 += val;
      }}
    }}
  }}

  int totalPix = width * height;
  f.mean_val = (float)(sum / totalPix);
  f.var_val = std::max(0.0f, (float)((sumSq / totalPix) - (f.mean_val * f.mean_val)));
  f.std_val = std::sqrt(std::max(0.0f, f.var_val));

  f.mean_gx = (gxCount > 0) ? (float)(sumGx / gxCount) : 0.0f;
  f.mean_gy = (gyCount > 0) ? (float)(sumGy / gyCount) : 0.0f;
  f.grad_ratio = (f.mean_gx + 1e-4f) / (f.mean_gy + 1e-4f);
  f.total_grad = f.mean_gx + f.mean_gy;

  float mQ1 = (float)(sumQ1 / qCount);
  float mQ2 = (float)(sumQ2 / qCount);
  float mQ3 = (float)(sumQ3 / qCount);
  float mQ4 = (float)(sumQ4 / qCount);

  float topMean = (mQ1 + mQ2) * 0.5f;
  float botMean = (mQ3 + mQ4) * 0.5f;
  float leftMean = (mQ1 + mQ3) * 0.5f;
  float rightMean = (mQ2 + mQ4) * 0.5f;

  f.diff_horz = std::abs(topMean - botMean);
  f.diff_vert = std::abs(leftMean - rightMean);

  float qMean = (mQ1 + mQ2 + mQ3 + mQ4) * 0.25f;
  f.quad_var = ((mQ1 - qMean) * (mQ1 - qMean) +
                (mQ2 - qMean) * (mQ2 - qMean) +
                (mQ3 - qMean) * (mQ3 - qMean) +
                (mQ4 - qMean) * (mQ4 - qMean)) * 0.25f;

  return f;
}}

// 12-Tree RandomForest Early-Termination Ensemble (returns P(NO_SPLIT) in [0, 1])
{"".join(tree_funcs)}
inline float predictNoSplitProb(const CuFeatures& f)
{{
  float sumProb =
    {sum_expr};
  return sumProb / {float(n_trees):.1f}f;
}}

// Compact 6-Class Decision Tree
inline int predictSplitMode(const CuFeatures& f)
{{
{multi_body}}}

// Hàm kiểm tra khả năng dừng sớm NO_SPLIT bằng xác suất RF ensemble
inline bool shouldEarlyTerminateNoSplit(const CuFeatures& f, float threshold = NO_SPLIT_PROB_THRESHOLD)
{{
  if (f.var_val == 0.0f) return true;
  return predictNoSplitProb(f) >= threshold;
}}

}} // namespace CuPredictor
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(cpp_content)
    print(f"\nGenerated C++ inference header successfully at: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Fast QTMT CU Partitioning Models")
    parser.add_argument("--dataset", type=str, default=DATASET_PATH, help="Path to CU dataset CSV")
    parser.add_argument("--per-qp", type=int, default=TARGET_PER_QP, help="Max samples per QP")
    args = parser.parse_args()

    X, y, groups = load_and_preprocess_dataset(args.dataset, per_qp=args.per_qp, random_state=42)
    clf_rf_bin, best_thresh, clf_tree = train_models(X, y, groups=groups)
    generate_cpp_header(clf_rf_bin, best_thresh, clf_tree, CPP_HEADER_PATH)
    print("\nTraining & Export pipeline completed successfully!")
