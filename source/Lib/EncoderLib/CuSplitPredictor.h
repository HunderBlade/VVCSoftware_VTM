#pragma once
// ==============================================================================
// VVC FAST QTMT CU PARTITIONING PREDICTOR (AUTO-GENERATED MACHINE LEARNING MODEL)
// Clean 4-QP Balanced Model (QP 22, 27, 32, 37) with 12-Tree Binary RandomForest
// Early-Termination Ensemble + 6-Class Decision Tree. Zero external dependencies.
// ==============================================================================

#include <cmath>
#include <cstdint>
#include <algorithm>

namespace CuPredictor {

static constexpr float NO_SPLIT_PROB_THRESHOLD = 0.60f;

enum SplitMode {
  MODE_NO_SPLIT = 0,
  MODE_QT_SPLIT = 1,
  MODE_BTH_SPLIT = 2,
  MODE_BTV_SPLIT = 3,
  MODE_TTH_SPLIT = 4,
  MODE_TTV_SPLIT = 5
};

struct CuFeatures {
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
};

// Trích xuất 16 đặc trưng trực tiếp từ bộ đệm điểm ảnh Luma C++
inline CuFeatures extractFeatures(const int16_t* src, ptrdiff_t stride, int width, int height, int qp)
{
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
  {
    const int16_t* row = src + y * stride;
    const int16_t* rowNext = (y < height - 1) ? (src + (y + 1) * stride) : nullptr;

    for (int x = 0; x < width; x++)
    {
      int val = (int)row[x];
      sum += val;
      sumSq += (double)val * val;

      if (x < width - 1)
      {
        sumGx += std::abs(val - (int)row[x + 1]);
        gxCount++;
      }
      if (rowNext)
      {
        sumGy += std::abs(val - (int)rowNext[x]);
        gyCount++;
      }

      if (y < hHalf)
      {
        if (x < wHalf) sumQ1 += val;
        else sumQ2 += val;
      }
      else
      {
        if (x < wHalf) sumQ3 += val;
        else sumQ4 += val;
      }
    }
  }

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
}

// 12-Tree RandomForest Early-Termination Ensemble (returns P(NO_SPLIT) in [0, 1])
inline float predictNoSplitTree_0(const CuFeatures& f)
{
  if (f.total_grad <= 22.85833f)
  {
    if (f.diff_vert <= 7.80859f)
    {
      if (f.qp <= 24.50000f)
      {
        if (f.std_val <= 6.00353f)
        {
          if (f.diff_horz <= 4.37500f)
          {
            if (f.mean_gy <= 5.62292f)
            {
              return 0.98416f;
            }
            else
            {
              return 0.89130f;
            }
          }
          else
          {
            return 0.85484f;
          }
        }
        else
        {
          if (f.aspect_ratio <= 0.75000f)
          {
            if (f.mean_gy <= 7.13710f)
            {
              return 0.39683f;
            }
            else
            {
              return 0.16183f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.57899f)
            {
              return 0.42016f;
            }
            else
            {
              return 0.63433f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 253.34172f)
        {
          if (f.std_val <= 8.54481f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.93936f;
            }
            else
            {
              return 0.99116f;
            }
          }
          else
          {
            if (f.diff_vert <= 5.71875f)
            {
              return 0.88686f;
            }
            else
            {
              return 0.84211f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 18.84180f)
          {
            if (f.std_val <= 26.55653f)
            {
              return 0.59002f;
            }
            else
            {
              return 0.28025f;
            }
          }
          else
          {
            if (f.std_val <= 28.60162f)
            {
              return 0.80418f;
            }
            else
            {
              return 0.64058f;
            }
          }
        }
      }
    }
    else
    {
      if (f.qp <= 29.50000f)
      {
        if (f.quad_var <= 107.41579f)
        {
          if (f.var_val <= 207.74873f)
          {
            if (f.grad_ratio <= 1.01480f)
            {
              return 0.66102f;
            }
            else
            {
              return 0.83696f;
            }
          }
          else
          {
            if (f.mean_gx <= 5.70625f)
            {
              return 0.07273f;
            }
            else
            {
              return 0.42053f;
            }
          }
        }
        else
        {
          if (f.std_val <= 17.65148f)
          {
            return 0.81818f;
          }
          else
          {
            if (f.total_grad <= 13.97500f)
            {
              return 0.55801f;
            }
            else
            {
              return 0.24205f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 9.35208f)
        {
          if (f.total_grad <= 16.14943f)
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.67742f;
            }
            else
            {
              return 0.86093f;
            }
          }
          else
          {
            if (f.var_val <= 417.13298f)
            {
              return 0.92157f;
            }
            else
            {
              return 0.51365f;
            }
          }
        }
        else
        {
          if (f.std_val <= 28.87355f)
          {
            if (f.mean_val <= 576.57129f)
            {
              return 0.79793f;
            }
            else
            {
              return 0.38462f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.42617f;
            }
            else
            {
              return 0.13000f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.var_val <= 3478.62231f)
    {
      if (f.var_val <= 979.49805f)
      {
        if (f.diff_vert <= 9.67188f)
        {
          if (f.std_val <= 19.37626f)
          {
            if (f.std_val <= 18.39771f)
            {
              return 0.79433f;
            }
            else
            {
              return 0.95082f;
            }
          }
          else
          {
            if (f.mean_val <= 407.98047f)
            {
              return 0.52962f;
            }
            else
            {
              return 0.69650f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 614.31866f)
            {
              return 0.58049f;
            }
            else
            {
              return 0.37067f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.96504f)
            {
              return 0.91875f;
            }
            else
            {
              return 0.71739f;
            }
          }
        }
      }
      else
      {
        if (f.width <= 24.00000f)
        {
          if (f.mean_val <= 179.35547f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.09206f;
            }
            else
            {
              return 0.39024f;
            }
          }
          else
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.14751f;
            }
            else
            {
              return 0.44604f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.59302f)
          {
            if (f.aspect_ratio <= 1.50000f)
            {
              return 0.20968f;
            }
            else
            {
              return 0.54088f;
            }
          }
          else
          {
            if (f.var_val <= 1240.74622f)
            {
              return 0.32203f;
            }
            else
            {
              return 0.07647f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 9252.33740f)
      {
        if (f.quad_var <= 256.19492f)
        {
          if (f.grad_ratio <= 0.48922f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.49142f;
            }
            else
            {
              return 0.26144f;
            }
          }
          else
          {
            if (f.std_val <= 67.50943f)
            {
              return 0.25714f;
            }
            else
            {
              return 0.07173f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.71033f)
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.08333f;
            }
            else
            {
              return 0.29323f;
            }
          }
          else
          {
            if (f.quad_var <= 5111.20361f)
            {
              return 0.14607f;
            }
            else
            {
              return 0.66667f;
            }
          }
        }
      }
      else
      {
        if (f.log2_w <= 4.50000f)
        {
          if (f.mean_gy <= 2.44792f)
          {
            if (f.diff_horz <= 1.39062f)
            {
              return 0.94828f;
            }
            else
            {
              return 0.52577f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.13545f;
            }
            else
            {
              return 0.01920f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 4.45020f)
          {
            if (f.diff_horz <= 104.42188f)
            {
              return 0.26667f;
            }
            else
            {
              return 0.02740f;
            }
          }
          else
          {
            if (f.mean_gx <= 96.13306f)
            {
              return 0.02245f;
            }
            else
            {
              return 0.13804f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_1(const CuFeatures& f)
{
  if (f.std_val <= 34.59472f)
  {
    if (f.total_grad <= 9.84126f)
    {
      if (f.mean_gx <= 4.86983f)
      {
        if (f.mean_gy <= 4.02762f)
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.mean_gx <= 2.45417f)
            {
              return 0.99283f;
            }
            else
            {
              return 0.95309f;
            }
          }
          else
          {
            if (f.std_val <= 11.07059f)
            {
              return 0.92780f;
            }
            else
            {
              return 0.63265f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 8.98125f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.92221f;
            }
            else
            {
              return 0.67308f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.47868f)
            {
              return 0.79310f;
            }
            else
            {
              return 0.86944f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.std_val <= 8.83813f)
          {
            return 0.75000f;
          }
          else
          {
            return 0.44000f;
          }
        }
        else
        {
          if (f.std_val <= 9.84361f)
          {
            return 1.00000f;
          }
          else
          {
            return 0.76923f;
          }
        }
      }
    }
    else
    {
      if (f.qp <= 24.50000f)
      {
        if (f.aspect_ratio <= 0.75000f)
        {
          if (f.mean_val <= 573.19141f)
          {
            if (f.std_val <= 23.03356f)
            {
              return 0.52542f;
            }
            else
            {
              return 0.23529f;
            }
          }
          else
          {
            if (f.var_val <= 70.75439f)
            {
              return 0.32468f;
            }
            else
            {
              return 0.03876f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 19.27433f)
          {
            if (f.std_val <= 7.03413f)
            {
              return 0.64655f;
            }
            else
            {
              return 0.40900f;
            }
          }
          else
          {
            if (f.quad_var <= 41.07007f)
            {
              return 0.77126f;
            }
            else
            {
              return 0.49315f;
            }
          }
        }
      }
      else
      {
        if (f.diff_vert <= 4.88672f)
        {
          if (f.var_val <= 275.84116f)
          {
            if (f.grad_ratio <= 0.46887f)
            {
              return 0.87593f;
            }
            else
            {
              return 0.92490f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.59438f;
            }
            else
            {
              return 0.83877f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 16.14943f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.64718f;
            }
            else
            {
              return 0.85275f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.53014f;
            }
            else
            {
              return 0.80150f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.std_val <= 81.12255f)
    {
      if (f.mean_gy <= 49.10618f)
      {
        if (f.height <= 24.00000f)
        {
          if (f.var_val <= 2992.73413f)
          {
            if (f.mean_gy <= 27.33333f)
            {
              return 0.34034f;
            }
            else
            {
              return 0.57318f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.25181f;
            }
            else
            {
              return 0.09857f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 5.05108f)
          {
            return 0.40741f;
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.03887f;
            }
            else
            {
              return 0.15611f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 62.25833f)
        {
          if (f.var_val <= 3744.47046f)
          {
            if (f.std_val <= 56.44865f)
            {
              return 0.67949f;
            }
            else
            {
              return 0.85821f;
            }
          }
          else
          {
            if (f.mean_val <= 485.73438f)
            {
              return 0.27381f;
            }
            else
            {
              return 0.41897f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.29523f)
          {
            return 0.37736f;
          }
          else
          {
            if (f.std_val <= 63.68707f)
            {
              return 0.91803f;
            }
            else
            {
              return 0.73259f;
            }
          }
        }
      }
    }
    else
    {
      if (f.log2_h <= 4.50000f)
      {
        if (f.total_grad <= 37.28958f)
        {
          if (f.grad_ratio <= 7.25963f)
          {
            if (f.var_val <= 14143.21191f)
            {
              return 0.24350f;
            }
            else
            {
              return 0.10000f;
            }
          }
          else
          {
            if (f.mean_val <= 200.65625f)
            {
              return 0.91228f;
            }
            else
            {
              return 0.66423f;
            }
          }
        }
        else
        {
          if (f.var_val <= 50323.95703f)
          {
            if (f.quad_var <= 3682.78406f)
            {
              return 0.17703f;
            }
            else
            {
              return 0.10569f;
            }
          }
          else
          {
            if (f.mean_val <= 699.89844f)
            {
              return 0.04357f;
            }
            else
            {
              return 0.10108f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 2.43145f)
        {
          return 0.43478f;
        }
        else
        {
          if (f.var_val <= 20807.57715f)
          {
            if (f.mean_val <= 877.74805f)
            {
              return 0.03833f;
            }
            else
            {
              return 0.26042f;
            }
          }
          else
          {
            if (f.mean_gx <= 104.75269f)
            {
              return 0.00264f;
            }
            else
            {
              return 0.02749f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_2(const CuFeatures& f)
{
  if (f.std_val <= 36.67688f)
  {
    if (f.qp <= 24.50000f)
    {
      if (f.mean_gy <= 4.12708f)
      {
        if (f.quad_var <= 22.06319f)
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.var_val <= 34.73544f)
            {
              return 0.98673f;
            }
            else
            {
              return 0.80000f;
            }
          }
          else
          {
            return 0.84524f;
          }
        }
        else
        {
          if (f.var_val <= 149.13548f)
          {
            return 0.78481f;
          }
          else
          {
            return 0.39286f;
          }
        }
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.mean_gy <= 7.26979f)
          {
            if (f.grad_ratio <= 1.27369f)
            {
              return 0.65371f;
            }
            else
            {
              return 0.20438f;
            }
          }
          else
          {
            if (f.mean_gy <= 12.14167f)
            {
              return 0.40733f;
            }
            else
            {
              return 0.58137f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.43740f)
          {
            if (f.diff_vert <= 1.28223f)
            {
              return 0.00000f;
            }
            else
            {
              return 0.10448f;
            }
          }
          else
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.27476f;
            }
            else
            {
              return 0.15888f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 17.49004f)
      {
        if (f.qp <= 29.50000f)
        {
          if (f.std_val <= 9.61696f)
          {
            if (f.std_val <= 7.44048f)
            {
              return 0.96656f;
            }
            else
            {
              return 0.85855f;
            }
          }
          else
          {
            if (f.mean_val <= 921.36914f)
            {
              return 0.73913f;
            }
            else
            {
              return 0.31915f;
            }
          }
        }
        else
        {
          if (f.var_val <= 123.39877f)
          {
            if (f.mean_gx <= 3.93854f)
            {
              return 0.99539f;
            }
            else
            {
              return 0.98041f;
            }
          }
          else
          {
            if (f.std_val <= 11.29612f)
            {
              return 0.65909f;
            }
            else
            {
              return 0.91778f;
            }
          }
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.grad_ratio <= 1.06622f)
          {
            if (f.std_val <= 28.60855f)
            {
              return 0.71803f;
            }
            else
            {
              return 0.58645f;
            }
          }
          else
          {
            if (f.diff_vert <= 38.61328f)
            {
              return 0.48829f;
            }
            else
            {
              return 0.86207f;
            }
          }
        }
        else
        {
          if (f.var_val <= 650.68408f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.41401f;
            }
            else
            {
              return 0.83654f;
            }
          }
          else
          {
            if (f.mean_val <= 595.49023f)
            {
              return 0.39200f;
            }
            else
            {
              return 0.17143f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.diff_vert <= 12.29492f)
    {
      if (f.height <= 24.00000f)
      {
        if (f.mean_gx <= 33.89167f)
        {
          if (f.diff_horz <= 107.64062f)
          {
            if (f.grad_ratio <= 0.78567f)
            {
              return 0.45015f;
            }
            else
            {
              return 0.20294f;
            }
          }
          else
          {
            if (f.mean_gy <= 30.53333f)
            {
              return 0.30108f;
            }
            else
            {
              return 0.14243f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 260.05162f)
          {
            if (f.mean_val <= 417.51367f)
            {
              return 0.16008f;
            }
            else
            {
              return 0.08353f;
            }
          }
          else
          {
            if (f.std_val <= 202.32605f)
            {
              return 0.60000f;
            }
            else
            {
              return 0.09459f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gx <= 5.20484f)
        {
          if (f.std_val <= 74.22495f)
          {
            return 0.14754f;
          }
          else
          {
            if (f.mean_gx <= 4.14140f)
            {
              return 0.64583f;
            }
            else
            {
              return 0.37079f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 32.30860f)
          {
            if (f.mean_gy <= 50.45464f)
            {
              return 0.07180f;
            }
            else
            {
              return 0.26000f;
            }
          }
          else
          {
            if (f.mean_gx <= 103.80164f)
            {
              return 0.01240f;
            }
            else
            {
              return 0.06818f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 83.62812f)
      {
        if (f.grad_ratio <= 0.47537f)
        {
          if (f.mean_gy <= 60.40833f)
          {
            if (f.height <= 24.00000f)
            {
              return 0.36392f;
            }
            else
            {
              return 0.04545f;
            }
          }
          else
          {
            if (f.mean_gx <= 24.46667f)
            {
              return 0.76087f;
            }
            else
            {
              return 1.00000f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.19362f;
            }
            else
            {
              return 0.38630f;
            }
          }
          else
          {
            if (f.std_val <= 44.99766f)
            {
              return 0.24752f;
            }
            else
            {
              return 0.05103f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 7.34938f)
        {
          if (f.mean_gx <= 86.66042f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.10434f;
            }
            else
            {
              return 0.02458f;
            }
          }
          else
          {
            if (f.var_val <= 45830.47656f)
            {
              return 0.22087f;
            }
            else
            {
              return 0.07073f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 36.09896f)
          {
            if (f.grad_ratio <= 32.87009f)
            {
              return 0.55676f;
            }
            else
            {
              return 0.90196f;
            }
          }
          else
          {
            if (f.diff_vert <= 43.28906f)
            {
              return 0.06522f;
            }
            else
            {
              return 0.24930f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_3(const CuFeatures& f)
{
  if (f.var_val <= 1081.00934f)
  {
    if (f.diff_vert <= 7.68164f)
    {
      if (f.qp <= 24.50000f)
      {
        if (f.var_val <= 37.48290f)
        {
          if (f.var_val <= 27.08240f)
          {
            if (f.mean_gx <= 2.45081f)
            {
              return 0.96809f;
            }
            else
            {
              return 1.00000f;
            }
          }
          else
          {
            if (f.diff_vert <= 1.34375f)
            {
              return 0.81579f;
            }
            else
            {
              return 0.90265f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.grad_ratio <= 0.49644f)
            {
              return 0.47470f;
            }
            else
            {
              return 0.59269f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.50529f)
            {
              return 0.11157f;
            }
            else
            {
              return 0.32599f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 14.55833f)
        {
          if (f.grad_ratio <= 1.44617f)
          {
            if (f.var_val <= 143.27852f)
            {
              return 0.93876f;
            }
            else
            {
              return 0.74189f;
            }
          }
          else
          {
            return 0.61333f;
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 299.49255f)
            {
              return 0.84250f;
            }
            else
            {
              return 0.58492f;
            }
          }
          else
          {
            if (f.mean_val <= 429.83594f)
            {
              return 0.77350f;
            }
            else
            {
              return 0.92203f;
            }
          }
        }
      }
    }
    else
    {
      if (f.total_grad <= 13.52345f)
      {
        if (f.mean_val <= 950.87500f)
        {
          if (f.std_val <= 13.16527f)
          {
            if (f.mean_val <= 177.48242f)
            {
              return 0.78750f;
            }
            else
            {
              return 0.94256f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.68607f)
            {
              return 0.43548f;
            }
            else
            {
              return 0.74146f;
            }
          }
        }
        else
        {
          return 0.45161f;
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.qp <= 29.50000f)
          {
            if (f.var_val <= 237.89615f)
            {
              return 0.78322f;
            }
            else
            {
              return 0.39703f;
            }
          }
          else
          {
            if (f.grad_ratio <= 1.19671f)
            {
              return 0.78141f;
            }
            else
            {
              return 0.65993f;
            }
          }
        }
        else
        {
          if (f.std_val <= 23.93031f)
          {
            if (f.grad_ratio <= 1.11200f)
            {
              return 0.77419f;
            }
            else
            {
              return 0.62500f;
            }
          }
          else
          {
            if (f.mean_gy <= 15.67137f)
            {
              return 0.19192f;
            }
            else
            {
              return 0.48000f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.std_val <= 81.03080f)
    {
      if (f.mean_gy <= 50.64409f)
      {
        if (f.var_val <= 2894.29248f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_gy <= 23.10625f)
            {
              return 0.32919f;
            }
            else
            {
              return 0.51339f;
            }
          }
          else
          {
            if (f.mean_gx <= 5.94167f)
            {
              return 0.36364f;
            }
            else
            {
              return 0.10909f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 62.15625f)
          {
            if (f.width <= 24.00000f)
            {
              return 0.19349f;
            }
            else
            {
              return 0.04304f;
            }
          }
          else
          {
            if (f.quad_var <= 3279.29688f)
            {
              return 0.30927f;
            }
            else
            {
              return 0.56000f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 0.27797f)
        {
          if (f.qp <= 29.50000f)
          {
            return 0.08824f;
          }
          else
          {
            return 0.28814f;
          }
        }
        else
        {
          if (f.quad_var <= 440.35022f)
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.35938f;
            }
            else
            {
              return 0.74259f;
            }
          }
          else
          {
            if (f.total_grad <= 88.48333f)
            {
              return 0.36486f;
            }
            else
            {
              return 0.59091f;
            }
          }
        }
      }
    }
    else
    {
      if (f.grad_ratio <= 0.09287f)
      {
        if (f.var_val <= 20478.23828f)
        {
          if (f.var_val <= 10131.15723f)
          {
            return 0.33333f;
          }
          else
          {
            if (f.quad_var <= 1424.15027f)
            {
              return 0.83929f;
            }
            else
            {
              return 0.69231f;
            }
          }
        }
        else
        {
          if (f.var_val <= 39613.78125f)
          {
            return 0.28846f;
          }
          else
          {
            return 0.52632f;
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 7.61526f)
        {
          if (f.quad_var <= 6984.59644f)
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.03804f;
            }
            else
            {
              return 0.14859f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.08260f;
            }
            else
            {
              return 0.01509f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 39.30830f)
          {
            if (f.diff_horz <= 1.49219f)
            {
              return 0.89024f;
            }
            else
            {
              return 0.59659f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.10877f;
            }
            else
            {
              return 0.39200f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_4(const CuFeatures& f)
{
  if (f.quad_var <= 187.46179f)
  {
    if (f.mean_gy <= 8.40521f)
    {
      if (f.var_val <= 256.30034f)
      {
        if (f.qp <= 24.50000f)
        {
          if (f.total_grad <= 8.98125f)
          {
            if (f.diff_horz <= 6.73438f)
            {
              return 0.91477f;
            }
            else
            {
              return 0.76963f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.53667f;
            }
            else
            {
              return 0.18243f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 1.50582f)
          {
            if (f.std_val <= 10.69968f)
            {
              return 0.95513f;
            }
            else
            {
              return 0.86835f;
            }
          }
          else
          {
            if (f.mean_val <= 532.80859f)
            {
              return 0.89091f;
            }
            else
            {
              return 0.61111f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 22.44192f)
        {
          if (f.mean_val <= 628.04346f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.43111f;
            }
            else
            {
              return 0.81659f;
            }
          }
          else
          {
            if (f.quad_var <= 71.51268f)
            {
              return 0.26984f;
            }
            else
            {
              return 0.47917f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 23.99219f)
          {
            if (f.mean_val <= 554.91016f)
            {
              return 0.24068f;
            }
            else
            {
              return 0.45946f;
            }
          }
          else
          {
            return 0.72222f;
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 31.20961f)
      {
        if (f.qp <= 29.50000f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_val <= 641.83398f)
            {
              return 0.59265f;
            }
            else
            {
              return 0.13750f;
            }
          }
          else
          {
            if (f.mean_val <= 532.03516f)
            {
              return 0.17692f;
            }
            else
            {
              return 0.39604f;
            }
          }
        }
        else
        {
          if (f.std_val <= 22.41529f)
          {
            if (f.total_grad <= 13.01351f)
            {
              return 0.97544f;
            }
            else
            {
              return 0.88300f;
            }
          }
          else
          {
            if (f.mean_val <= 427.84375f)
            {
              return 0.56836f;
            }
            else
            {
              return 0.72973f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 42.87292f)
        {
          if (f.std_val <= 42.66110f)
          {
            if (f.mean_gy <= 22.83884f)
            {
              return 0.28970f;
            }
            else
            {
              return 0.59016f;
            }
          }
          else
          {
            if (f.diff_vert <= 5.48047f)
            {
              return 0.05385f;
            }
            else
            {
              return 0.13311f;
            }
          }
        }
        else
        {
          if (f.std_val <= 67.61623f)
          {
            if (f.total_grad <= 70.33158f)
            {
              return 0.46043f;
            }
            else
            {
              return 0.70410f;
            }
          }
          else
          {
            if (f.mean_gy <= 62.46586f)
            {
              return 0.16284f;
            }
            else
            {
              return 0.48936f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.quad_var <= 1002.32626f)
    {
      if (f.std_val <= 37.67324f)
      {
        if (f.std_val <= 28.58724f)
        {
          if (f.quad_var <= 469.91386f)
          {
            if (f.mean_gx <= 4.32184f)
            {
              return 0.84492f;
            }
            else
            {
              return 0.60796f;
            }
          }
          else
          {
            return 0.96429f;
          }
        }
        else
        {
          if (f.qp <= 29.50000f)
          {
            if (f.total_grad <= 36.12500f)
            {
              return 0.26055f;
            }
            else
            {
              return 0.63265f;
            }
          }
          else
          {
            if (f.diff_vert <= 41.80859f)
            {
              return 0.59929f;
            }
            else
            {
              return 0.86842f;
            }
          }
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.qp <= 34.50000f)
          {
            if (f.grad_ratio <= 0.46537f)
            {
              return 0.35431f;
            }
            else
            {
              return 0.16748f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.35517f;
            }
            else
            {
              return 0.18077f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 2.78711f)
          {
            if (f.std_val <= 72.82093f)
            {
              return 0.09412f;
            }
            else
            {
              return 0.44156f;
            }
          }
          else
          {
            if (f.quad_var <= 964.18198f)
            {
              return 0.05115f;
            }
            else
            {
              return 0.28571f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 83.62987f)
      {
        if (f.grad_ratio <= 0.72537f)
        {
          if (f.total_grad <= 23.84392f)
          {
            if (f.qp <= 24.50000f)
            {
              return 0.12500f;
            }
            else
            {
              return 0.69643f;
            }
          }
          else
          {
            if (f.total_grad <= 61.89167f)
            {
              return 0.26714f;
            }
            else
            {
              return 0.54730f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.std_val <= 44.90501f)
            {
              return 0.61111f;
            }
            else
            {
              return 0.18058f;
            }
          }
          else
          {
            if (f.mean_gy <= 9.75000f)
            {
              return 0.76250f;
            }
            else
            {
              return 0.32033f;
            }
          }
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.mean_gy <= 2.52083f)
          {
            if (f.grad_ratio <= 27.23043f)
            {
              return 0.59615f;
            }
            else
            {
              return 0.88333f;
            }
          }
          else
          {
            if (f.mean_gx <= 3.11667f)
            {
              return 0.58537f;
            }
            else
            {
              return 0.11606f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 1.32031f)
          {
            return 0.31481f;
          }
          else
          {
            if (f.mean_gx <= 6.99167f)
            {
              return 0.16327f;
            }
            else
            {
              return 0.01827f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_5(const CuFeatures& f)
{
  if (f.std_val <= 36.30939f)
  {
    if (f.var_val <= 257.05960f)
    {
      if (f.height <= 24.00000f)
      {
        if (f.qp <= 24.50000f)
        {
          if (f.grad_ratio <= 0.58335f)
          {
            if (f.mean_gx <= 2.98125f)
            {
              return 0.71154f;
            }
            else
            {
              return 0.42645f;
            }
          }
          else
          {
            if (f.std_val <= 6.56647f)
            {
              return 0.95066f;
            }
            else
            {
              return 0.68456f;
            }
          }
        }
        else
        {
          if (f.qp <= 29.50000f)
          {
            if (f.width <= 24.00000f)
            {
              return 0.88893f;
            }
            else
            {
              return 0.84901f;
            }
          }
          else
          {
            if (f.quad_var <= 4.21190f)
            {
              return 0.99401f;
            }
            else
            {
              return 0.96681f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 32.04155f)
        {
          if (f.qp <= 29.50000f)
          {
            return 0.92045f;
          }
          else
          {
            return 1.00000f;
          }
        }
        else
        {
          if (f.std_val <= 7.84305f)
          {
            if (f.diff_horz <= 4.97461f)
            {
              return 0.76246f;
            }
            else
            {
              return 0.84375f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.58977f)
            {
              return 0.63712f;
            }
            else
            {
              return 0.77410f;
            }
          }
        }
      }
    }
    else
    {
      if (f.qp <= 34.50000f)
      {
        if (f.height <= 24.00000f)
        {
          if (f.mean_val <= 131.20703f)
          {
            if (f.var_val <= 817.65652f)
            {
              return 0.35849f;
            }
            else
            {
              return 0.12000f;
            }
          }
          else
          {
            if (f.diff_horz <= 21.74609f)
            {
              return 0.51340f;
            }
            else
            {
              return 0.63765f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 23.48790f)
          {
            if (f.mean_val <= 626.61133f)
            {
              return 0.29375f;
            }
            else
            {
              return 0.01695f;
            }
          }
          else
          {
            return 0.63793f;
          }
        }
      }
      else
      {
        if (f.std_val <= 28.73888f)
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.mean_gy <= 12.23723f)
            {
              return 0.86278f;
            }
            else
            {
              return 0.94606f;
            }
          }
          else
          {
            if (f.quad_var <= 74.58743f)
            {
              return 0.60000f;
            }
            else
            {
              return 0.85135f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 473.56250f)
          {
            if (f.grad_ratio <= 0.50031f)
            {
              return 0.47826f;
            }
            else
            {
              return 0.68826f;
            }
          }
          else
          {
            if (f.mean_val <= 607.27344f)
            {
              return 0.85093f;
            }
            else
            {
              return 0.55670f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.height <= 24.00000f)
    {
      if (f.grad_ratio <= 0.49190f)
      {
        if (f.var_val <= 6572.68481f)
        {
          if (f.mean_gy <= 60.60000f)
          {
            if (f.var_val <= 4671.30005f)
            {
              return 0.49605f;
            }
            else
            {
              return 0.28381f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.73519f;
            }
            else
            {
              return 0.79279f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 12.96484f)
          {
            if (f.std_val <= 134.31956f)
            {
              return 0.32168f;
            }
            else
            {
              return 0.15729f;
            }
          }
          else
          {
            if (f.std_val <= 119.93319f)
            {
              return 0.17562f;
            }
            else
            {
              return 0.07234f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 3492.73499f)
        {
          if (f.aspect_ratio <= 1.50000f)
          {
            if (f.mean_val <= 163.62695f)
            {
              return 0.15441f;
            }
            else
            {
              return 0.38195f;
            }
          }
          else
          {
            if (f.diff_horz <= 23.04688f)
            {
              return 0.07080f;
            }
            else
            {
              return 0.29139f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.mean_gy <= 2.52083f)
            {
              return 0.65041f;
            }
            else
            {
              return 0.14910f;
            }
          }
          else
          {
            if (f.total_grad <= 19.99976f)
            {
              return 0.44615f;
            }
            else
            {
              return 0.04816f;
            }
          }
        }
      }
    }
    else
    {
      if (f.mean_gx <= 4.88958f)
      {
        if (f.grad_ratio <= 0.31353f)
        {
          if (f.mean_gx <= 4.10528f)
          {
            return 0.45283f;
          }
          else
          {
            return 0.09259f;
          }
        }
        else
        {
          return 0.77358f;
        }
      }
      else
      {
        if (f.std_val <= 81.88283f)
        {
          if (f.mean_gy <= 49.00403f)
          {
            if (f.mean_gy <= 11.74093f)
            {
              return 0.17073f;
            }
            else
            {
              return 0.04323f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.39851f)
            {
              return 0.40000f;
            }
            else
            {
              return 0.70690f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 8.57026f)
          {
            if (f.diff_vert <= 5.83984f)
            {
              return 0.07838f;
            }
            else
            {
              return 0.01172f;
            }
          }
          else
          {
            return 0.29577f;
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_6(const CuFeatures& f)
{
  if (f.var_val <= 979.49805f)
  {
    if (f.mean_gy <= 7.11888f)
    {
      if (f.qp <= 24.50000f)
      {
        if (f.grad_ratio <= 1.52247f)
        {
          if (f.quad_var <= 2.43618f)
          {
            if (f.var_val <= 32.72255f)
            {
              return 0.97790f;
            }
            else
            {
              return 0.62069f;
            }
          }
          else
          {
            if (f.diff_vert <= 1.69141f)
            {
              return 0.55056f;
            }
            else
            {
              return 0.70248f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 29.12276f)
          {
            return 0.31915f;
          }
          else
          {
            return 0.04918f;
          }
        }
      }
      else
      {
        if (f.var_val <= 412.65137f)
        {
          if (f.mean_gx <= 4.39375f)
          {
            if (f.var_val <= 61.42498f)
            {
              return 0.98935f;
            }
            else
            {
              return 0.90155f;
            }
          }
          else
          {
            if (f.mean_val <= 944.28125f)
            {
              return 0.90453f;
            }
            else
            {
              return 0.57534f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.diff_vert <= 13.58203f)
            {
              return 0.42574f;
            }
            else
            {
              return 0.73077f;
            }
          }
          else
          {
            return 0.32099f;
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 290.05473f)
      {
        if (f.grad_ratio <= 0.57544f)
        {
          if (f.total_grad <= 12.54120f)
          {
            if (f.grad_ratio <= 0.48750f)
            {
              return 0.71206f;
            }
            else
            {
              return 0.77970f;
            }
          }
          else
          {
            if (f.mean_val <= 566.02344f)
            {
              return 0.84906f;
            }
            else
            {
              return 0.61871f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 4.68225f)
          {
            if (f.qp <= 24.50000f)
            {
              return 0.40000f;
            }
            else
            {
              return 0.86111f;
            }
          }
          else
          {
            if (f.mean_gy <= 11.63320f)
            {
              return 0.82307f;
            }
            else
            {
              return 0.93609f;
            }
          }
        }
      }
      else
      {
        if (f.mean_val <= 608.03125f)
        {
          if (f.diff_vert <= 4.12891f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.64873f;
            }
            else
            {
              return 0.88825f;
            }
          }
          else
          {
            if (f.total_grad <= 24.41458f)
            {
              return 0.53895f;
            }
            else
            {
              return 0.66498f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 16.72083f)
          {
            if (f.diff_vert <= 19.12500f)
            {
              return 0.35040f;
            }
            else
            {
              return 0.67391f;
            }
          }
          else
          {
            if (f.quad_var <= 26.73325f)
            {
              return 0.91071f;
            }
            else
            {
              return 0.60000f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.var_val <= 6570.19312f)
    {
      if (f.mean_gy <= 44.99167f)
      {
        if (f.std_val <= 48.78436f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_val <= 170.07617f)
            {
              return 0.21628f;
            }
            else
            {
              return 0.44761f;
            }
          }
          else
          {
            if (f.std_val <= 45.12436f)
            {
              return 0.20961f;
            }
            else
            {
              return 0.08276f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 23.58323f)
          {
            if (f.qp <= 24.50000f)
            {
              return 0.14074f;
            }
            else
            {
              return 0.46791f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.22091f;
            }
            else
            {
              return 0.05718f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 66.20431f)
        {
          if (f.mean_val <= 368.25195f)
          {
            return 0.36765f;
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.74622f;
            }
            else
            {
              return 0.36667f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 17.37891f)
          {
            if (f.mean_gx <= 20.15074f)
            {
              return 0.11017f;
            }
            else
            {
              return 0.55789f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.27844f)
            {
              return 0.16949f;
            }
            else
            {
              return 0.60641f;
            }
          }
        }
      }
    }
    else
    {
      if (f.height <= 24.00000f)
      {
        if (f.grad_ratio <= 7.35122f)
        {
          if (f.var_val <= 14257.54248f)
          {
            if (f.total_grad <= 99.81458f)
            {
              return 0.16181f;
            }
            else
            {
              return 0.33973f;
            }
          }
          else
          {
            if (f.total_grad <= 193.10001f)
            {
              return 0.08006f;
            }
            else
            {
              return 0.20351f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 33.99167f)
          {
            if (f.diff_horz <= 1.50977f)
            {
              return 0.89831f;
            }
            else
            {
              return 0.67925f;
            }
          }
          else
          {
            if (f.total_grad <= 67.26667f)
            {
              return 0.44076f;
            }
            else
            {
              return 0.17695f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 2.71270f)
        {
          return 0.54545f;
        }
        else
        {
          if (f.grad_ratio <= 0.20135f)
          {
            if (f.diff_horz <= 65.22656f)
            {
              return 0.38710f;
            }
            else
            {
              return 0.04545f;
            }
          }
          else
          {
            if (f.total_grad <= 22.62107f)
            {
              return 0.22222f;
            }
            else
            {
              return 0.01669f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_7(const CuFeatures& f)
{
  if (f.std_val <= 34.67613f)
  {
    if (f.var_val <= 255.26759f)
    {
      if (f.std_val <= 6.01427f)
      {
        if (f.std_val <= 5.19890f)
        {
          if (f.mean_val <= 969.56641f)
          {
            if (f.diff_horz <= 0.07227f)
            {
              return 0.97778f;
            }
            else
            {
              return 0.99704f;
            }
          }
          else
          {
            if (f.total_grad <= 3.26156f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.95522f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 628.95703f)
          {
            if (f.std_val <= 5.30225f)
            {
              return 0.86047f;
            }
            else
            {
              return 0.95745f;
            }
          }
          else
          {
            if (f.total_grad <= 8.57708f)
            {
              return 0.79310f;
            }
            else
            {
              return 0.95122f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 7.27050f)
        {
          if (f.mean_val <= 188.07812f)
          {
            if (f.mean_gy <= 5.22500f)
            {
              return 0.74424f;
            }
            else
            {
              return 0.59914f;
            }
          }
          else
          {
            if (f.mean_val <= 592.42383f)
            {
              return 0.89827f;
            }
            else
            {
              return 0.80495f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 585.56445f)
          {
            if (f.total_grad <= 15.99597f)
            {
              return 0.77831f;
            }
            else
            {
              return 0.91455f;
            }
          }
          else
          {
            if (f.diff_horz <= 4.48633f)
            {
              return 0.71014f;
            }
            else
            {
              return 0.65819f;
            }
          }
        }
      }
    }
    else
    {
      if (f.log2_h <= 4.50000f)
      {
        if (f.grad_ratio <= 1.17231f)
        {
          if (f.std_val <= 28.60323f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.61847f;
            }
            else
            {
              return 0.89512f;
            }
          }
          else
          {
            if (f.mean_val <= 260.49609f)
            {
              return 0.29536f;
            }
            else
            {
              return 0.60088f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 10.17204f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.33582f;
            }
            else
            {
              return 0.75658f;
            }
          }
          else
          {
            if (f.diff_horz <= 2.10938f)
            {
              return 0.54167f;
            }
            else
            {
              return 0.38532f;
            }
          }
        }
      }
      else
      {
        if (f.mean_val <= 423.82031f)
        {
          if (f.mean_gx <= 11.72083f)
          {
            if (f.var_val <= 641.80603f)
            {
              return 0.14667f;
            }
            else
            {
              return 0.32075f;
            }
          }
          else
          {
            return 0.39130f;
          }
        }
        else
        {
          if (f.mean_gy <= 21.59274f)
          {
            if (f.std_val <= 25.65499f)
            {
              return 0.54167f;
            }
            else
            {
              return 0.27811f;
            }
          }
          else
          {
            return 0.71154f;
          }
        }
      }
    }
  }
  else
  {
    if (f.mean_gx <= 35.90417f)
    {
      if (f.var_val <= 7045.24463f)
      {
        if (f.grad_ratio <= 0.49143f)
        {
          if (f.total_grad <= 70.79167f)
          {
            if (f.grad_ratio <= 0.22613f)
            {
              return 0.18690f;
            }
            else
            {
              return 0.38743f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.70864f;
            }
            else
            {
              return 0.41129f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.mean_gy <= 48.78333f)
            {
              return 0.19493f;
            }
            else
            {
              return 0.67949f;
            }
          }
          else
          {
            if (f.std_val <= 59.36836f)
            {
              return 0.48506f;
            }
            else
            {
              return 0.21891f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 36.50605f)
        {
          if (f.diff_horz <= 6.15820f)
          {
            if (f.grad_ratio <= 2.77069f)
            {
              return 0.20370f;
            }
            else
            {
              return 0.73418f;
            }
          }
          else
          {
            if (f.diff_vert <= 13.25781f)
            {
              return 0.30196f;
            }
            else
            {
              return 0.12007f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 3.74496f)
          {
            if (f.quad_var <= 1531.52649f)
            {
              return 0.79710f;
            }
            else
            {
              return 0.60920f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.12903f;
            }
            else
            {
              return 0.01601f;
            }
          }
        }
      }
    }
    else
    {
      if (f.quad_var <= 6971.37891f)
      {
        if (f.height <= 24.00000f)
        {
          if (f.grad_ratio <= 1.30556f)
          {
            if (f.diff_vert <= 139.99219f)
            {
              return 0.16837f;
            }
            else
            {
              return 0.33333f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.06261f;
            }
            else
            {
              return 0.14062f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 56.67292f)
          {
            return 0.13043f;
          }
          else
          {
            if (f.mean_gx <= 75.32541f)
            {
              return 0.00129f;
            }
            else
            {
              return 0.03414f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 189.22501f)
        {
          if (f.diff_horz <= 8.20312f)
          {
            if (f.total_grad <= 51.70000f)
            {
              return 0.33962f;
            }
            else
            {
              return 0.09030f;
            }
          }
          else
          {
            if (f.diff_vert <= 8.67383f)
            {
              return 0.14286f;
            }
            else
            {
              return 0.03454f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 196.04688f)
          {
            if (f.mean_gy <= 145.75833f)
            {
              return 0.19369f;
            }
            else
            {
              return 0.07538f;
            }
          }
          else
          {
            if (f.var_val <= 58364.61133f)
            {
              return 0.04000f;
            }
            else
            {
              return 0.00000f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_8(const CuFeatures& f)
{
  if (f.total_grad <= 23.30208f)
  {
    if (f.quad_var <= 113.37842f)
    {
      if (f.qp <= 24.50000f)
      {
        if (f.total_grad <= 9.19546f)
        {
          if (f.var_val <= 62.45885f)
          {
            if (f.quad_var <= 1.13622f)
            {
              return 0.99587f;
            }
            else
            {
              return 0.90815f;
            }
          }
          else
          {
            if (f.var_val <= 114.92244f)
            {
              return 0.54444f;
            }
            else
            {
              return 0.70526f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_val <= 586.94531f)
            {
              return 0.60049f;
            }
            else
            {
              return 0.44319f;
            }
          }
          else
          {
            if (f.mean_gy <= 7.17440f)
            {
              return 0.29530f;
            }
            else
            {
              return 0.12715f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 18.04341f)
        {
          if (f.qp <= 29.50000f)
          {
            if (f.var_val <= 63.12460f)
            {
              return 0.95585f;
            }
            else
            {
              return 0.77033f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.94645f;
            }
            else
            {
              return 0.99008f;
            }
          }
        }
        else
        {
          if (f.var_val <= 650.18875f)
          {
            if (f.mean_gy <= 13.38481f)
            {
              return 0.54644f;
            }
            else
            {
              return 0.82114f;
            }
          }
          else
          {
            if (f.aspect_ratio <= 0.75000f)
            {
              return 0.16000f;
            }
            else
            {
              return 0.36502f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 756.12732f)
      {
        if (f.mean_gy <= 7.26458f)
        {
          if (f.grad_ratio <= 1.05432f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.79487f;
            }
            else
            {
              return 0.96795f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.26882f;
            }
            else
            {
              return 0.76531f;
            }
          }
        }
        else
        {
          if (f.var_val <= 286.73523f)
          {
            return 0.84337f;
          }
          else
          {
            if (f.diff_horz <= 35.14062f)
            {
              return 0.56211f;
            }
            else
            {
              return 0.85714f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.std_val <= 56.77641f)
            {
              return 0.26212f;
            }
            else
            {
              return 0.45509f;
            }
          }
          else
          {
            if (f.diff_vert <= 5.72656f)
            {
              return 0.22222f;
            }
            else
            {
              return 0.04321f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.quad_var <= 326.60822f)
            {
              return 0.45385f;
            }
            else
            {
              return 0.67757f;
            }
          }
          else
          {
            if (f.diff_horz <= 69.76758f)
            {
              return 0.21244f;
            }
            else
            {
              return 0.61194f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.grad_ratio <= 0.84200f)
    {
      if (f.total_grad <= 42.65323f)
      {
        if (f.diff_vert <= 13.93555f)
        {
          if (f.var_val <= 1002.27237f)
          {
            if (f.total_grad <= 40.78542f)
            {
              return 0.71903f;
            }
            else
            {
              return 0.98795f;
            }
          }
          else
          {
            if (f.diff_horz <= 122.59375f)
            {
              return 0.34056f;
            }
            else
            {
              return 0.11538f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 215.52377f)
          {
            if (f.var_val <= 1699.65698f)
            {
              return 0.56364f;
            }
            else
            {
              return 0.08511f;
            }
          }
          else
          {
            if (f.quad_var <= 4296.77686f)
            {
              return 0.23966f;
            }
            else
            {
              return 0.05899f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 6116.83887f)
        {
          if (f.std_val <= 46.70573f)
          {
            if (f.total_grad <= 55.46021f)
            {
              return 0.58904f;
            }
            else
            {
              return 0.78495f;
            }
          }
          else
          {
            if (f.total_grad <= 70.37500f)
            {
              return 0.24934f;
            }
            else
            {
              return 0.63867f;
            }
          }
        }
        else
        {
          if (f.var_val <= 15210.73486f)
          {
            if (f.mean_gx <= 4.96875f)
            {
              return 0.60194f;
            }
            else
            {
              return 0.20066f;
            }
          }
          else
          {
            if (f.mean_gx <= 74.74167f)
            {
              return 0.06797f;
            }
            else
            {
              return 0.19339f;
            }
          }
        }
      }
    }
    else
    {
      if (f.diff_horz <= 34.78516f)
      {
        if (f.std_val <= 36.49298f)
        {
          if (f.mean_val <= 592.11719f)
          {
            if (f.mean_val <= 171.06445f)
            {
              return 0.25664f;
            }
            else
            {
              return 0.56624f;
            }
          }
          else
          {
            if (f.diff_horz <= 10.08594f)
            {
              return 0.12389f;
            }
            else
            {
              return 0.38824f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 30.78736f)
          {
            if (f.width <= 24.00000f)
            {
              return 0.18165f;
            }
            else
            {
              return 0.03584f;
            }
          }
          else
          {
            return 0.81159f;
          }
        }
      }
      else
      {
        if (f.std_val <= 79.97766f)
        {
          if (f.aspect_ratio <= 0.75000f)
          {
            if (f.var_val <= 4191.28345f)
            {
              return 0.10465f;
            }
            else
            {
              return 0.00000f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.26974f;
            }
            else
            {
              return 0.02190f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.total_grad <= 203.63957f)
            {
              return 0.08141f;
            }
            else
            {
              return 0.21242f;
            }
          }
          else
          {
            if (f.diff_horz <= 60.89062f)
            {
              return 0.01807f;
            }
            else
            {
              return 0.00129f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_9(const CuFeatures& f)
{
  if (f.total_grad <= 26.60000f)
  {
    if (f.quad_var <= 75.54919f)
    {
      if (f.mean_gy <= 7.34274f)
      {
        if (f.mean_gy <= 4.05417f)
        {
          if (f.var_val <= 96.97533f)
          {
            if (f.var_val <= 26.58024f)
            {
              return 0.99300f;
            }
            else
            {
              return 0.92329f;
            }
          }
          else
          {
            if (f.quad_var <= 65.32834f)
            {
              return 0.52667f;
            }
            else
            {
              return 0.95652f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 1.28430f)
          {
            if (f.total_grad <= 8.98125f)
            {
              return 0.88351f;
            }
            else
            {
              return 0.79532f;
            }
          }
          else
          {
            if (f.mean_gy <= 6.09435f)
            {
              return 0.67518f;
            }
            else
            {
              return 0.54098f;
            }
          }
        }
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.std_val <= 18.13847f)
          {
            if (f.qp <= 24.50000f)
            {
              return 0.46081f;
            }
            else
            {
              return 0.88784f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.66779f)
            {
              return 0.64844f;
            }
            else
            {
              return 0.37079f;
            }
          }
        }
        else
        {
          if (f.qp <= 24.50000f)
          {
            if (f.mean_gx <= 6.24140f)
            {
              return 0.07177f;
            }
            else
            {
              return 0.38182f;
            }
          }
          else
          {
            if (f.total_grad <= 18.16334f)
            {
              return 0.77358f;
            }
            else
            {
              return 0.51724f;
            }
          }
        }
      }
    }
    else
    {
      if (f.total_grad <= 15.53958f)
      {
        if (f.std_val <= 24.07738f)
        {
          if (f.mean_val <= 607.45215f)
          {
            if (f.total_grad <= 12.09311f)
            {
              return 0.88642f;
            }
            else
            {
              return 0.72669f;
            }
          }
          else
          {
            if (f.total_grad <= 9.70000f)
            {
              return 0.90164f;
            }
            else
            {
              return 0.59412f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 21.90625f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.45342f;
            }
            else
            {
              return 0.29592f;
            }
          }
          else
          {
            if (f.diff_vert <= 2.60938f)
            {
              return 0.82667f;
            }
            else
            {
              return 0.62896f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.var_val <= 816.66959f)
          {
            if (f.mean_gy <= 15.58333f)
            {
              return 0.41203f;
            }
            else
            {
              return 0.78431f;
            }
          }
          else
          {
            if (f.mean_gy <= 15.40417f)
            {
              return 0.20159f;
            }
            else
            {
              return 0.38380f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.diff_vert <= 9.63281f)
            {
              return 0.74327f;
            }
            else
            {
              return 0.54406f;
            }
          }
          else
          {
            if (f.mean_gx <= 9.75208f)
            {
              return 0.47297f;
            }
            else
            {
              return 0.18788f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 42.66996f)
    {
      if (f.var_val <= 1193.77039f)
      {
        if (f.qp <= 34.50000f)
        {
          if (f.mean_val <= 493.32812f)
          {
            if (f.mean_val <= 126.60156f)
            {
              return 0.27174f;
            }
            else
            {
              return 0.50240f;
            }
          }
          else
          {
            if (f.quad_var <= 173.30078f)
            {
              return 0.70956f;
            }
            else
            {
              return 0.22951f;
            }
          }
        }
        else
        {
          if (f.var_val <= 873.23816f)
          {
            if (f.mean_gx <= 9.71976f)
            {
              return 0.78000f;
            }
            else
            {
              return 0.93808f;
            }
          }
          else
          {
            if (f.quad_var <= 185.45852f)
            {
              return 0.80645f;
            }
            else
            {
              return 0.63918f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 10.36171f)
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.mean_gy <= 35.93387f)
            {
              return 0.23235f;
            }
            else
            {
              return 0.65591f;
            }
          }
          else
          {
            if (f.mean_gy <= 27.77917f)
            {
              return 0.05159f;
            }
            else
            {
              return 0.21250f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 35.37500f)
          {
            if (f.grad_ratio <= 30.83022f)
            {
              return 0.31667f;
            }
            else
            {
              return 0.81356f;
            }
          }
          else
          {
            return 0.79310f;
          }
        }
      }
    }
    else
    {
      if (f.height <= 24.00000f)
      {
        if (f.std_val <= 81.03080f)
        {
          if (f.total_grad <= 75.26875f)
          {
            if (f.mean_val <= 135.33789f)
            {
              return 0.07391f;
            }
            else
            {
              return 0.34102f;
            }
          }
          else
          {
            if (f.mean_gy <= 49.25000f)
            {
              return 0.23923f;
            }
            else
            {
              return 0.71319f;
            }
          }
        }
        else
        {
          if (f.var_val <= 14509.13916f)
          {
            if (f.mean_val <= 147.26758f)
            {
              return 0.02941f;
            }
            else
            {
              return 0.18191f;
            }
          }
          else
          {
            if (f.total_grad <= 193.88844f)
            {
              return 0.08176f;
            }
            else
            {
              return 0.19286f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gx <= 33.91398f)
        {
          if (f.quad_var <= 202.89963f)
          {
            if (f.mean_gy <= 49.06048f)
            {
              return 0.15190f;
            }
            else
            {
              return 0.41353f;
            }
          }
          else
          {
            if (f.total_grad <= 81.33508f)
            {
              return 0.00941f;
            }
            else
            {
              return 0.07343f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 52.60232f)
          {
            return 0.14286f;
          }
          else
          {
            if (f.grad_ratio <= 3.91058f)
            {
              return 0.00726f;
            }
            else
            {
              return 0.03333f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_10(const CuFeatures& f)
{
  if (f.var_val <= 1161.98767f)
  {
    if (f.total_grad <= 9.02826f)
    {
      if (f.std_val <= 5.61122f)
      {
        if (f.diff_horz <= 4.34375f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.quad_var <= 7.88953f)
            {
              return 0.99715f;
            }
            else
            {
              return 0.95652f;
            }
          }
          else
          {
            if (f.mean_val <= 488.97559f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.95455f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 5.82031f)
          {
            return 0.89091f;
          }
          else
          {
            return 1.00000f;
          }
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.mean_val <= 146.91406f)
          {
            if (f.var_val <= 59.78877f)
            {
              return 0.91379f;
            }
            else
            {
              return 0.61111f;
            }
          }
          else
          {
            if (f.quad_var <= 3.68472f)
            {
              return 0.75229f;
            }
            else
            {
              return 0.92593f;
            }
          }
        }
        else
        {
          if (f.qp <= 29.50000f)
          {
            if (f.mean_gy <= 2.87097f)
            {
              return 0.84091f;
            }
            else
            {
              return 0.51429f;
            }
          }
          else
          {
            return 0.90411f;
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 252.41685f)
      {
        if (f.mean_val <= 587.71680f)
        {
          if (f.total_grad <= 16.89301f)
          {
            if (f.aspect_ratio <= 1.50000f)
            {
              return 0.81941f;
            }
            else
            {
              return 0.69189f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.89045f;
            }
            else
            {
              return 0.98020f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_gy <= 8.65417f)
            {
              return 0.78226f;
            }
            else
            {
              return 0.66376f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.59062f)
            {
              return 0.63490f;
            }
            else
            {
              return 0.84000f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 29.55060f)
        {
          if (f.total_grad <= 24.78925f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.59774f;
            }
            else
            {
              return 0.39394f;
            }
          }
          else
          {
            if (f.mean_gy <= 17.09167f)
            {
              return 0.59885f;
            }
            else
            {
              return 0.75630f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 36.18333f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.33197f;
            }
            else
            {
              return 0.67474f;
            }
          }
          else
          {
            if (f.var_val <= 1051.25116f)
            {
              return 0.71958f;
            }
            else
            {
              return 0.54777f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.mean_gx <= 33.54583f)
    {
      if (f.qp <= 34.50000f)
      {
        if (f.quad_var <= 176.97855f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_gy <= 31.20833f)
            {
              return 0.21963f;
            }
            else
            {
              return 0.54158f;
            }
          }
          else
          {
            if (f.mean_gy <= 49.79436f)
            {
              return 0.03965f;
            }
            else
            {
              return 0.47826f;
            }
          }
        }
        else
        {
          if (f.std_val <= 81.03080f)
          {
            if (f.diff_vert <= 5.60156f)
            {
              return 0.38390f;
            }
            else
            {
              return 0.21546f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.14075f;
            }
            else
            {
              return 0.02803f;
            }
          }
        }
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.quad_var <= 2050.33630f)
          {
            if (f.std_val <= 58.88221f)
            {
              return 0.55234f;
            }
            else
            {
              return 0.36136f;
            }
          }
          else
          {
            if (f.mean_gy <= 8.18750f)
            {
              return 0.69863f;
            }
            else
            {
              return 0.21785f;
            }
          }
        }
        else
        {
          if (f.std_val <= 43.04235f)
          {
            return 0.40845f;
          }
          else
          {
            if (f.quad_var <= 312.78705f)
            {
              return 0.16667f;
            }
            else
            {
              return 0.06485f;
            }
          }
        }
      }
    }
    else
    {
      if (f.aspect_ratio <= 0.75000f)
      {
        if (f.mean_gy <= 9.70968f)
        {
          return 0.17647f;
        }
        else
        {
          if (f.std_val <= 128.43880f)
          {
            if (f.total_grad <= 105.64045f)
            {
              return 0.02961f;
            }
            else
            {
              return 0.20930f;
            }
          }
          else
          {
            if (f.mean_gx <= 132.55729f)
            {
              return 0.00493f;
            }
            else
            {
              return 0.07500f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 220.54812f)
        {
          if (f.std_val <= 67.23511f)
          {
            if (f.quad_var <= 375.40176f)
            {
              return 0.43089f;
            }
            else
            {
              return 0.20149f;
            }
          }
          else
          {
            if (f.total_grad <= 193.73750f)
            {
              return 0.10128f;
            }
            else
            {
              return 0.22277f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 7.72147f)
          {
            if (f.total_grad <= 292.42326f)
            {
              return 0.03819f;
            }
            else
            {
              return 0.15894f;
            }
          }
          else
          {
            return 0.23611f;
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_11(const CuFeatures& f)
{
  if (f.mean_gx <= 10.11875f)
  {
    if (f.var_val <= 756.12732f)
    {
      if (f.qp <= 24.50000f)
      {
        if (f.std_val <= 6.11739f)
        {
          if (f.diff_horz <= 1.82422f)
          {
            if (f.std_val <= 5.54543f)
            {
              return 0.99424f;
            }
            else
            {
              return 0.92308f;
            }
          }
          else
          {
            if (f.mean_gy <= 3.77604f)
            {
              return 0.94845f;
            }
            else
            {
              return 0.73016f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 8.98125f)
          {
            if (f.mean_gx <= 3.94583f)
            {
              return 0.81277f;
            }
            else
            {
              return 0.64835f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.51280f;
            }
            else
            {
              return 0.16972f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 255.26759f)
        {
          if (f.width <= 24.00000f)
          {
            if (f.std_val <= 11.25825f)
            {
              return 0.95658f;
            }
            else
            {
              return 0.86534f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.44755f)
            {
              return 0.77492f;
            }
            else
            {
              return 0.89042f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.quad_var <= 85.39725f)
            {
              return 0.51343f;
            }
            else
            {
              return 0.66066f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.87440f;
            }
            else
            {
              return 0.68182f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 1390.36511f)
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.mean_gy <= 16.27083f)
          {
            if (f.grad_ratio <= 1.13905f)
            {
              return 0.44610f;
            }
            else
            {
              return 0.73256f;
            }
          }
          else
          {
            if (f.total_grad <= 30.78333f)
            {
              return 0.63374f;
            }
            else
            {
              return 0.77419f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 11.48286f)
          {
            return 0.18824f;
          }
          else
          {
            return 0.37255f;
          }
        }
      }
      else
      {
        if (f.mean_val <= 284.17578f)
        {
          if (f.mean_gx <= 5.33199f)
          {
            if (f.grad_ratio <= 0.21766f)
            {
              return 0.41844f;
            }
            else
            {
              return 0.72637f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.44853f)
            {
              return 0.32420f;
            }
            else
            {
              return 0.15294f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 47.39453f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.25624f;
            }
            else
            {
              return 0.11787f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.74026f;
            }
            else
            {
              return 0.20588f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.mean_gx <= 24.05417f)
    {
      if (f.var_val <= 2053.56348f)
      {
        if (f.qp <= 34.50000f)
        {
          if (f.total_grad <= 36.08333f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.40506f;
            }
            else
            {
              return 0.12261f;
            }
          }
          else
          {
            if (f.var_val <= 1007.03125f)
            {
              return 0.78133f;
            }
            else
            {
              return 0.49020f;
            }
          }
        }
        else
        {
          if (f.var_val <= 979.49805f)
          {
            if (f.mean_gy <= 13.01250f)
            {
              return 0.76136f;
            }
            else
            {
              return 0.92513f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.62454f;
            }
            else
            {
              return 0.38298f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 78.24417f)
        {
          if (f.diff_vert <= 12.51562f)
          {
            if (f.total_grad <= 70.33158f)
            {
              return 0.25298f;
            }
            else
            {
              return 0.70833f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.26141f;
            }
            else
            {
              return 0.07197f;
            }
          }
        }
        else
        {
          if (f.std_val <= 118.92416f)
          {
            if (f.quad_var <= 5355.26953f)
            {
              return 0.13844f;
            }
            else
            {
              return 0.30222f;
            }
          }
          else
          {
            if (f.mean_gy <= 2.56008f)
            {
              return 0.75385f;
            }
            else
            {
              return 0.05654f;
            }
          }
        }
      }
    }
    else
    {
      if (f.quad_var <= 747.68433f)
      {
        if (f.grad_ratio <= 0.45991f)
        {
          if (f.var_val <= 13717.60645f)
          {
            if (f.mean_gy <= 61.32258f)
            {
              return 0.47436f;
            }
            else
            {
              return 0.78804f;
            }
          }
          else
          {
            if (f.total_grad <= 172.94167f)
            {
              return 0.16393f;
            }
            else
            {
              return 0.06897f;
            }
          }
        }
        else
        {
          if (f.std_val <= 59.13544f)
          {
            if (f.grad_ratio <= 0.90905f)
            {
              return 0.77778f;
            }
            else
            {
              return 0.20157f;
            }
          }
          else
          {
            if (f.mean_gx <= 82.78750f)
            {
              return 0.11340f;
            }
            else
            {
              return 0.24879f;
            }
          }
        }
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.width <= 24.00000f)
          {
            if (f.mean_val <= 83.13672f)
            {
              return 0.80392f;
            }
            else
            {
              return 0.13013f;
            }
          }
          else
          {
            if (f.total_grad <= 242.04678f)
            {
              return 0.03154f;
            }
            else
            {
              return 0.28148f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 7.30975f)
          {
            if (f.std_val <= 113.72146f)
            {
              return 0.03226f;
            }
            else
            {
              return 0.00818f;
            }
          }
          else
          {
            return 0.20755f;
          }
        }
      }
    }
  }
}

inline float predictNoSplitProb(const CuFeatures& f)
{
  float sumProb =
    predictNoSplitTree_0(f) +
    predictNoSplitTree_1(f) +
    predictNoSplitTree_2(f) +
    predictNoSplitTree_3(f) +
    predictNoSplitTree_4(f) +
    predictNoSplitTree_5(f) +
    predictNoSplitTree_6(f) +
    predictNoSplitTree_7(f) +
    predictNoSplitTree_8(f) +
    predictNoSplitTree_9(f) +
    predictNoSplitTree_10(f) +
    predictNoSplitTree_11(f);
  return sumProb / 12.0f;
}

// Compact 6-Class Decision Tree
inline int predictSplitMode(const CuFeatures& f)
{
  if (f.std_val <= 35.58727f)
  {
    if (f.qp <= 24.50000f)
    {
      if (f.total_grad <= 9.09425f)
      {
        return 0; // mode: NO_SPLIT
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.mean_gx <= 5.21458f)
          {
            if (f.mean_gy <= 7.26458f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.total_grad <= 12.61667f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 2; // mode: BTH
              }
            }
          }
          else
          {
            if (f.grad_ratio <= 1.23420f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.var_val <= 176.65198f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 5; // mode: TTV
              }
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.75861f)
          {
            if (f.mean_gx <= 9.30000f)
            {
              return 2; // mode: BTH
            }
            else
            {
              return 0; // mode: NO_SPLIT
            }
          }
          else
          {
            if (f.std_val <= 18.37103f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              return 2; // mode: BTH
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 16.00386f)
      {
        return 0; // mode: NO_SPLIT
      }
      else
      {
        if (f.qp <= 34.50000f)
        {
          if (f.grad_ratio <= 1.20304f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.mean_val <= 494.47656f)
              {
                return 2; // mode: BTH
              }
              else
              {
                return 0; // mode: NO_SPLIT
              }
            }
          }
          else
          {
            if (f.mean_gy <= 7.02917f)
            {
              if (f.width <= 24.00000f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 3; // mode: BTV
              }
            }
            else
            {
              if (f.grad_ratio <= 1.38365f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 3; // mode: BTV
              }
            }
          }
        }
        else
        {
          return 0; // mode: NO_SPLIT
        }
      }
    }
  }
  else
  {
    if (f.grad_ratio <= 0.87611f)
    {
      if (f.var_val <= 7396.77661f)
      {
        if (f.total_grad <= 71.18320f)
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.var_val <= 3377.30469f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.total_grad <= 24.23310f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 2; // mode: BTH
              }
            }
          }
          else
          {
            if (f.total_grad <= 16.29412f)
            {
              if (f.diff_vert <= 2.28906f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 2; // mode: BTH
              }
            }
            else
            {
              return 2; // mode: BTH
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.46415f)
          {
            if (f.grad_ratio <= 0.27761f)
            {
              if (f.diff_horz <= 8.56641f)
              {
                return 4; // mode: TTH
              }
              else
              {
                return 2; // mode: BTH
              }
            }
            else
            {
              if (f.aspect_ratio <= 0.75000f)
              {
                return 2; // mode: BTH
              }
              else
              {
                return 0; // mode: NO_SPLIT
              }
            }
          }
          else
          {
            if (f.var_val <= 3880.37073f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              return 2; // mode: BTH
            }
          }
        }
      }
      else
      {
        if (f.log2_w <= 4.50000f)
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.mean_gx <= 4.39167f)
            {
              if (f.mean_gy <= 36.10000f)
              {
                return 4; // mode: TTH
              }
              else
              {
                return 0; // mode: NO_SPLIT
              }
            }
            else
            {
              if (f.grad_ratio <= 0.57807f)
              {
                return 4; // mode: TTH
              }
              else
              {
                return 2; // mode: BTH
              }
            }
          }
          else
          {
            if (f.mean_gx <= 5.23750f)
            {
              if (f.diff_vert <= 2.77344f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 4; // mode: TTH
              }
            }
            else
            {
              return 2; // mode: BTH
            }
          }
        }
        else
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.grad_ratio <= 0.71729f)
            {
              if (f.diff_vert <= 38.05469f)
              {
                return 4; // mode: TTH
              }
              else
              {
                return 3; // mode: BTV
              }
            }
            else
            {
              return 3; // mode: BTV
            }
          }
          else
          {
            if (f.diff_vert <= 96.42676f)
            {
              if (f.grad_ratio <= 0.32167f)
              {
                return 2; // mode: BTH
              }
              else
              {
                return 1; // mode: QT
              }
            }
            else
            {
              return 1; // mode: QT
            }
          }
        }
      }
    }
    else
    {
      if (f.log2_h <= 4.50000f)
      {
        if (f.aspect_ratio <= 1.50000f)
        {
          if (f.total_grad <= 37.29792f)
          {
            if (f.qp <= 34.50000f)
            {
              if (f.grad_ratio <= 17.43053f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 0; // mode: NO_SPLIT
              }
            }
            else
            {
              return 0; // mode: NO_SPLIT
            }
          }
          else
          {
            if (f.grad_ratio <= 1.23644f)
            {
              if (f.diff_horz <= 76.70312f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 2; // mode: BTH
              }
            }
            else
            {
              if (f.diff_horz <= 64.67188f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 5; // mode: TTV
              }
            }
          }
        }
        else
        {
          if (f.mean_gy <= 2.54479f)
          {
            return 0; // mode: NO_SPLIT
          }
          else
          {
            if (f.mean_gy <= 15.04063f)
            {
              return 3; // mode: BTV
            }
            else
            {
              if (f.grad_ratio <= 2.83020f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 5; // mode: TTV
              }
            }
          }
        }
      }
      else
      {
        if (f.log2_w <= 4.50000f)
        {
          if (f.grad_ratio <= 1.70829f)
          {
            return 2; // mode: BTH
          }
          else
          {
            if (f.grad_ratio <= 3.89957f)
            {
              if (f.var_val <= 59535.85156f)
              {
                return 2; // mode: BTH
              }
              else
              {
                return 4; // mode: TTH
              }
            }
            else
            {
              if (f.diff_horz <= 4.84375f)
              {
                return 0; // mode: NO_SPLIT
              }
              else
              {
                return 3; // mode: BTV
              }
            }
          }
        }
        else
        {
          if (f.mean_gy <= 23.53427f)
          {
            if (f.qp <= 29.50000f)
            {
              if (f.mean_gy <= 9.44607f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 1; // mode: QT
              }
            }
            else
            {
              if (f.diff_horz <= 37.83496f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 1; // mode: QT
              }
            }
          }
          else
          {
            return 1; // mode: QT
          }
        }
      }
    }
  }
}

// Hàm kiểm tra khả năng dừng sớm NO_SPLIT bằng xác suất RF ensemble
inline bool shouldEarlyTerminateNoSplit(const CuFeatures& f, float threshold = NO_SPLIT_PROB_THRESHOLD)
{
  if (f.var_val == 0.0f) return true;
  return predictNoSplitProb(f) >= threshold;
}

} // namespace CuPredictor
