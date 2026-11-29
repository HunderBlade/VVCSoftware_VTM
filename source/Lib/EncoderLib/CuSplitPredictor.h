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
  if (f.total_grad <= 26.14032f)
  {
    if (f.mean_gx <= 3.28542f)
    {
      if (f.quad_var <= 12.22897f)
      {
        if (f.std_val <= 6.34469f)
        {
          if (f.mean_val <= 365.26367f)
          {
            if (f.quad_var <= 0.95859f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.99206f;
            }
          }
          else
          {
            if (f.qp <= 24.50000f)
            {
              return 0.91011f;
            }
            else
            {
              return 0.97009f;
            }
          }
        }
        else
        {
          if (f.std_val <= 7.91410f)
          {
            return 0.91837f;
          }
          else
          {
            return 0.83908f;
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 0.22322f)
        {
          if (f.var_val <= 3251.21106f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.38318f;
            }
            else
            {
              return 0.74419f;
            }
          }
          else
          {
            return 0.23333f;
          }
        }
        else
        {
          if (f.total_grad <= 5.97272f)
          {
            if (f.mean_gy <= 2.15833f)
            {
              return 0.99242f;
            }
            else
            {
              return 0.93750f;
            }
          }
          else
          {
            if (f.mean_val <= 200.91406f)
            {
              return 0.59259f;
            }
            else
            {
              return 0.81425f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 21.91435f)
      {
        if (f.std_val <= 14.23080f)
        {
          if (f.mean_gy <= 3.12917f)
          {
            if (f.grad_ratio <= 5.58921f)
            {
              return 0.82662f;
            }
            else
            {
              return 0.93902f;
            }
          }
          else
          {
            if (f.var_val <= 104.23273f)
            {
              return 0.88199f;
            }
            else
            {
              return 0.71528f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 3.34167f)
          {
            if (f.diff_horz <= 14.79688f)
            {
              return 0.79377f;
            }
            else
            {
              return 0.96078f;
            }
          }
          else
          {
            if (f.quad_var <= 63.19695f)
            {
              return 0.58351f;
            }
            else
            {
              return 0.68781f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 15.92500f)
        {
          if (f.diff_vert <= 22.96875f)
          {
            if (f.total_grad <= 12.89698f)
            {
              return 0.61677f;
            }
            else
            {
              return 0.45131f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.72037f;
            }
            else
            {
              return 0.48387f;
            }
          }
        }
        else
        {
          if (f.var_val <= 798.74747f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.28932f;
            }
            else
            {
              return 0.70833f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.37645f;
            }
            else
            {
              return 0.25108f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 42.97066f)
    {
      if (f.var_val <= 961.53998f)
      {
        if (f.var_val <= 733.64197f)
        {
          if (f.diff_vert <= 0.48828f)
          {
            return 0.71233f;
          }
          else
          {
            if (f.diff_vert <= 4.31250f)
            {
              return 0.48942f;
            }
            else
            {
              return 0.60252f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.diff_vert <= 19.66211f)
            {
              return 0.24540f;
            }
            else
            {
              return 0.58462f;
            }
          }
          else
          {
            if (f.diff_horz <= 9.64844f)
            {
              return 0.67143f;
            }
            else
            {
              return 0.84043f;
            }
          }
        }
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.grad_ratio <= 10.79432f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.17859f;
            }
            else
            {
              return 0.40035f;
            }
          }
          else
          {
            if (f.std_val <= 73.74623f)
            {
              return 0.47273f;
            }
            else
            {
              return 0.84298f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 795.69016f)
          {
            if (f.mean_gy <= 9.15927f)
            {
              return 0.43478f;
            }
            else
            {
              return 0.10739f;
            }
          }
          else
          {
            if (f.var_val <= 4495.48755f)
            {
              return 0.11628f;
            }
            else
            {
              return 0.04223f;
            }
          }
        }
      }
    }
    else
    {
      if (f.mean_gy <= 2.45000f)
      {
        return 1.00000f;
      }
      else
      {
        if (f.quad_var <= 2355.74988f)
        {
          if (f.var_val <= 4059.93079f)
          {
            if (f.total_grad <= 70.18988f)
            {
              return 0.26846f;
            }
            else
            {
              return 0.54321f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.11402f;
            }
            else
            {
              return 0.20228f;
            }
          }
        }
        else
        {
          if (f.std_val <= 157.02592f)
          {
            if (f.mean_gx <= 7.89987f)
            {
              return 0.47518f;
            }
            else
            {
              return 0.09040f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.05588f;
            }
            else
            {
              return 0.00452f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_1(const CuFeatures& f)
{
  if (f.std_val <= 28.98044f)
  {
    if (f.total_grad <= 8.52876f)
    {
      if (f.mean_gx <= 2.94792f)
      {
        if (f.mean_gy <= 3.22917f)
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.grad_ratio <= 0.93864f)
            {
              return 0.95041f;
            }
            else
            {
              return 0.98656f;
            }
          }
          else
          {
            if (f.std_val <= 3.27714f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.95312f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 2.30753f)
          {
            return 0.98039f;
          }
          else
          {
            if (f.mean_val <= 353.85156f)
            {
              return 0.69231f;
            }
            else
            {
              return 0.96000f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 0.75667f)
        {
          return 0.68182f;
        }
        else
        {
          if (f.qp <= 24.50000f)
          {
            if (f.diff_vert <= 2.50586f)
            {
              return 0.89109f;
            }
            else
            {
              return 0.69101f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.94875f;
            }
            else
            {
              return 0.82524f;
            }
          }
        }
      }
    }
    else
    {
      if (f.qp <= 29.50000f)
      {
        if (f.var_val <= 210.62671f)
        {
          if (f.mean_val <= 873.81250f)
          {
            if (f.mean_gy <= 3.02083f)
            {
              return 0.81250f;
            }
            else
            {
              return 0.61930f;
            }
          }
          else
          {
            if (f.diff_horz <= 3.38281f)
            {
              return 0.96552f;
            }
            else
            {
              return 0.71154f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 777.54688f)
          {
            if (f.mean_gy <= 3.58333f)
            {
              return 0.71514f;
            }
            else
            {
              return 0.37283f;
            }
          }
          else
          {
            if (f.total_grad <= 22.54167f)
            {
              return 0.34459f;
            }
            else
            {
              return 0.07634f;
            }
          }
        }
      }
      else
      {
        if (f.quad_var <= 30.99325f)
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 401.00931f)
            {
              return 0.88590f;
            }
            else
            {
              return 0.55435f;
            }
          }
          else
          {
            if (f.total_grad <= 18.21042f)
            {
              return 0.99430f;
            }
            else
            {
              return 0.94571f;
            }
          }
        }
        else
        {
          if (f.var_val <= 430.64185f)
          {
            if (f.var_val <= 278.34300f)
            {
              return 0.91653f;
            }
            else
            {
              return 0.81878f;
            }
          }
          else
          {
            if (f.quad_var <= 197.62346f)
            {
              return 0.64681f;
            }
            else
            {
              return 0.82096f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.std_val <= 81.52285f)
    {
      if (f.total_grad <= 19.06415f)
      {
        if (f.qp <= 29.50000f)
        {
          if (f.quad_var <= 606.67270f)
          {
            if (f.diff_vert <= 35.54688f)
            {
              return 0.13589f;
            }
            else
            {
              return 0.43056f;
            }
          }
          else
          {
            if (f.mean_gy <= 3.73118f)
            {
              return 0.70879f;
            }
            else
            {
              return 0.36215f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 6.11080f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.67427f;
            }
            else
            {
              return 0.40860f;
            }
          }
          else
          {
            return 0.94030f;
          }
        }
      }
      else
      {
        if (f.log2_h <= 4.50000f)
        {
          if (f.grad_ratio <= 11.04324f)
          {
            if (f.std_val <= 50.17804f)
            {
              return 0.34980f;
            }
            else
            {
              return 0.23153f;
            }
          }
          else
          {
            if (f.diff_horz <= 1.20508f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.55072f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 7.37383f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.06619f;
            }
            else
            {
              return 0.20248f;
            }
          }
          else
          {
            return 0.82979f;
          }
        }
      }
    }
    else
    {
      if (f.grad_ratio <= 7.70709f)
      {
        if (f.total_grad <= 36.06495f)
        {
          if (f.qp <= 29.50000f)
          {
            if (f.grad_ratio <= 0.14154f)
            {
              return 0.53061f;
            }
            else
            {
              return 0.09240f;
            }
          }
          else
          {
            if (f.aspect_ratio <= 1.50000f)
            {
              return 0.33442f;
            }
            else
            {
              return 0.12651f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 0.10965f)
          {
            if (f.std_val <= 121.21987f)
            {
              return 0.47445f;
            }
            else
            {
              return 0.28947f;
            }
          }
          else
          {
            if (f.quad_var <= 604.05191f)
            {
              return 0.17973f;
            }
            else
            {
              return 0.07206f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 20.65386f)
        {
          if (f.diff_horz <= 11.66211f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.28470f;
            }
            else
            {
              return 0.57285f;
            }
          }
          else
          {
            if (f.mean_val <= 601.75781f)
            {
              return 0.16364f;
            }
            else
            {
              return 0.04167f;
            }
          }
        }
        else
        {
          return 0.96203f;
        }
      }
    }
  }
}
inline float predictNoSplitTree_2(const CuFeatures& f)
{
  if (f.std_val <= 28.98044f)
  {
    if (f.std_val <= 14.59506f)
    {
      if (f.mean_gy <= 2.83602f)
      {
        if (f.quad_var <= 15.54565f)
        {
          if (f.diff_horz <= 0.71484f)
          {
            if (f.var_val <= 12.48669f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.96026f;
            }
          }
          else
          {
            if (f.var_val <= 21.44199f)
            {
              return 0.99729f;
            }
            else
            {
              return 0.92469f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 3.45000f)
          {
            if (f.diff_vert <= 3.07031f)
            {
              return 0.85507f;
            }
            else
            {
              return 0.95631f;
            }
          }
          else
          {
            if (f.mean_val <= 482.04688f)
            {
              return 0.51880f;
            }
            else
            {
              return 0.89968f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 74.99423f)
        {
          if (f.quad_var <= 2.26974f)
          {
            return 0.98361f;
          }
          else
          {
            if (f.diff_vert <= 1.35156f)
            {
              return 0.80734f;
            }
            else
            {
              return 0.92678f;
            }
          }
        }
        else
        {
          if (f.qp <= 24.50000f)
          {
            if (f.total_grad <= 6.78142f)
            {
              return 0.75758f;
            }
            else
            {
              return 0.48077f;
            }
          }
          else
          {
            if (f.mean_gy <= 6.09792f)
            {
              return 0.84358f;
            }
            else
            {
              return 0.90476f;
            }
          }
        }
      }
    }
    else
    {
      if (f.diff_horz <= 17.93164f)
      {
        if (f.mean_gy <= 3.72224f)
        {
          if (f.diff_vert <= 12.91211f)
          {
            if (f.total_grad <= 16.67823f)
            {
              return 0.91601f;
            }
            else
            {
              return 0.55405f;
            }
          }
          else
          {
            if (f.qp <= 24.50000f)
            {
              return 0.47445f;
            }
            else
            {
              return 0.78125f;
            }
          }
        }
        else
        {
          if (f.std_val <= 23.62645f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.34621f;
            }
            else
            {
              return 0.81220f;
            }
          }
          else
          {
            if (f.diff_horz <= 4.72266f)
            {
              return 0.55824f;
            }
            else
            {
              return 0.44421f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 426.21881f)
        {
          if (f.quad_var <= 169.14401f)
          {
            if (f.mean_gx <= 11.50833f)
            {
              return 0.73889f;
            }
            else
            {
              return 0.95385f;
            }
          }
          else
          {
            if (f.diff_horz <= 23.31250f)
            {
              return 0.98361f;
            }
            else
            {
              return 0.86628f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 283.32031f)
          {
            if (f.total_grad <= 18.54325f)
            {
              return 0.77473f;
            }
            else
            {
              return 0.39683f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.33494f;
            }
            else
            {
              return 0.71212f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.var_val <= 4115.74414f)
    {
      if (f.total_grad <= 16.32500f)
      {
        if (f.mean_val <= 168.91406f)
        {
          return 0.12000f;
        }
        else
        {
          if (f.quad_var <= 464.75632f)
          {
            if (f.grad_ratio <= 1.44466f)
            {
              return 0.29197f;
            }
            else
            {
              return 0.62264f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.57870f;
            }
            else
            {
              return 0.78756f;
            }
          }
        }
      }
      else
      {
        if (f.aspect_ratio <= 0.75000f)
        {
          if (f.var_val <= 1994.90106f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.11178f;
            }
            else
            {
              return 0.48466f;
            }
          }
          else
          {
            if (f.mean_gx <= 8.97917f)
            {
              return 0.32500f;
            }
            else
            {
              return 0.09160f;
            }
          }
        }
        else
        {
          if (f.var_val <= 2154.39453f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.39135f;
            }
            else
            {
              return 0.23741f;
            }
          }
          else
          {
            if (f.mean_gx <= 36.65417f)
            {
              return 0.26024f;
            }
            else
            {
              return 0.41985f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 12342.82520f)
      {
        if (f.total_grad <= 133.35000f)
        {
          if (f.mean_gy <= 3.35417f)
          {
            if (f.mean_gy <= 2.18542f)
            {
              return 0.90877f;
            }
            else
            {
              return 0.49451f;
            }
          }
          else
          {
            if (f.mean_gx <= 4.79375f)
            {
              return 0.39796f;
            }
            else
            {
              return 0.13835f;
            }
          }
        }
        else
        {
          if (f.qp <= 24.50000f)
          {
            return 0.49333f;
          }
          else
          {
            if (f.diff_horz <= 31.98438f)
            {
              return 0.82105f;
            }
            else
            {
              return 0.48936f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 0.14120f)
        {
          if (f.diff_horz <= 148.28516f)
          {
            if (f.mean_gx <= 7.36042f)
            {
              return 0.53595f;
            }
            else
            {
              return 0.14925f;
            }
          }
          else
          {
            if (f.diff_horz <= 196.66797f)
            {
              return 0.05263f;
            }
            else
            {
              return 0.26316f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.09069f;
            }
            else
            {
              return 0.02558f;
            }
          }
          else
          {
            if (f.diff_horz <= 5.56152f)
            {
              return 0.08383f;
            }
            else
            {
              return 0.00705f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_3(const CuFeatures& f)
{
  if (f.var_val <= 839.86603f)
  {
    if (f.diff_horz <= 2.40234f)
    {
      if (f.var_val <= 77.43682f)
      {
        if (f.var_val <= 19.78003f)
        {
          if (f.diff_vert <= 1.90820f)
          {
            return 1.00000f;
          }
          else
          {
            if (f.var_val <= 8.54459f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.97633f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 2.91016f)
          {
            if (f.qp <= 24.50000f)
            {
              return 0.90526f;
            }
            else
            {
              return 1.00000f;
            }
          }
          else
          {
            if (f.mean_gx <= 4.67742f)
            {
              return 0.93916f;
            }
            else
            {
              return 0.76471f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.total_grad <= 25.76405f)
          {
            if (f.mean_val <= 469.87891f)
            {
              return 0.50787f;
            }
            else
            {
              return 0.68837f;
            }
          }
          else
          {
            if (f.var_val <= 565.05606f)
            {
              return 0.17273f;
            }
            else
            {
              return 0.50000f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.var_val <= 287.93755f)
            {
              return 0.93172f;
            }
            else
            {
              return 0.82353f;
            }
          }
          else
          {
            if (f.diff_horz <= 0.86523f)
            {
              return 0.89286f;
            }
            else
            {
              return 0.67500f;
            }
          }
        }
      }
    }
    else
    {
      if (f.total_grad <= 9.01250f)
      {
        if (f.qp <= 24.50000f)
        {
          if (f.std_val <= 8.22612f)
          {
            if (f.std_val <= 4.82456f)
            {
              return 0.96341f;
            }
            else
            {
              return 0.87261f;
            }
          }
          else
          {
            if (f.total_grad <= 7.64167f)
            {
              return 0.75263f;
            }
            else
            {
              return 0.48966f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 5.00781f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.92308f;
            }
            else
            {
              return 0.98400f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.85283f;
            }
            else
            {
              return 0.92081f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 17.75208f)
        {
          if (f.grad_ratio <= 2.78191f)
          {
            if (f.std_val <= 11.06830f)
            {
              return 0.84713f;
            }
            else
            {
              return 0.59946f;
            }
          }
          else
          {
            if (f.grad_ratio <= 4.20256f)
            {
              return 0.86068f;
            }
            else
            {
              return 0.70085f;
            }
          }
        }
        else
        {
          if (f.std_val <= 13.53249f)
          {
            return 0.89474f;
          }
          else
          {
            if (f.quad_var <= 243.05582f)
            {
              return 0.51716f;
            }
            else
            {
              return 0.66372f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 32.45067f)
    {
      if (f.qp <= 34.50000f)
      {
        if (f.total_grad <= 15.94973f)
        {
          if (f.mean_gy <= 3.65833f)
          {
            if (f.grad_ratio <= 3.44431f)
            {
              return 0.63265f;
            }
            else
            {
              return 0.83673f;
            }
          }
          else
          {
            if (f.quad_var <= 518.87701f)
            {
              return 0.22819f;
            }
            else
            {
              return 0.56771f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 2.92634f)
          {
            if (f.mean_gx <= 20.64567f)
            {
              return 0.46774f;
            }
            else
            {
              return 0.81366f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.25135f;
            }
            else
            {
              return 0.08898f;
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
            if (f.grad_ratio <= 0.37954f)
            {
              return 0.46875f;
            }
            else
            {
              return 0.62657f;
            }
          }
          else
          {
            if (f.quad_var <= 514.24966f)
            {
              return 0.46875f;
            }
            else
            {
              return 0.27059f;
            }
          }
        }
        else
        {
          if (f.var_val <= 1183.95953f)
          {
            return 0.71429f;
          }
          else
          {
            if (f.mean_gy <= 4.76512f)
            {
              return 0.61224f;
            }
            else
            {
              return 0.29740f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 75.49539f)
      {
        if (f.mean_gy <= 1.57870f)
        {
          return 1.00000f;
        }
        else
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.var_val <= 2432.12183f)
            {
              return 0.36248f;
            }
            else
            {
              return 0.23315f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.04722f;
            }
            else
            {
              return 0.18116f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 111.11909f)
        {
          if (f.mean_gy <= 3.35417f)
          {
            if (f.quad_var <= 2591.04102f)
            {
              return 0.67442f;
            }
            else
            {
              return 0.96154f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.10179f;
            }
            else
            {
              return 0.20221f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 8.63958f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.09442f;
            }
            else
            {
              return 0.36223f;
            }
          }
          else
          {
            if (f.mean_gy <= 4.60228f)
            {
              return 0.37368f;
            }
            else
            {
              return 0.06367f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_4(const CuFeatures& f)
{
  if (f.quad_var <= 214.76244f)
  {
    if (f.mean_gy <= 3.93125f)
    {
      if (f.var_val <= 64.49105f)
      {
        if (f.std_val <= 4.60718f)
        {
          if (f.total_grad <= 4.61875f)
          {
            if (f.total_grad <= 4.52093f)
            {
              return 0.99583f;
            }
            else
            {
              return 0.96512f;
            }
          }
          else
          {
            return 1.00000f;
          }
        }
        else
        {
          if (f.mean_gx <= 7.42608f)
          {
            if (f.total_grad <= 7.41250f)
            {
              return 0.94274f;
            }
            else
            {
              return 0.81111f;
            }
          }
          else
          {
            return 1.00000f;
          }
        }
      }
      else
      {
        if (f.std_val <= 23.02862f)
        {
          if (f.mean_val <= 486.78906f)
          {
            if (f.diff_horz <= 2.71484f)
            {
              return 0.84388f;
            }
            else
            {
              return 0.68308f;
            }
          }
          else
          {
            if (f.mean_gy <= 3.47500f)
            {
              return 0.90189f;
            }
            else
            {
              return 0.75472f;
            }
          }
        }
        else
        {
          if (f.std_val <= 53.27991f)
          {
            if (f.std_val <= 36.95359f)
            {
              return 0.55866f;
            }
            else
            {
              return 0.22414f;
            }
          }
          else
          {
            return 0.78161f;
          }
        }
      }
    }
    else
    {
      if (f.grad_ratio <= 1.30924f)
      {
        if (f.total_grad <= 25.22083f)
        {
          if (f.std_val <= 19.98027f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.54750f;
            }
            else
            {
              return 0.88877f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.50418f;
            }
            else
            {
              return 0.35664f;
            }
          }
        }
        else
        {
          if (f.std_val <= 27.34801f)
          {
            if (f.diff_horz <= 5.28906f)
            {
              return 0.60000f;
            }
            else
            {
              return 0.48321f;
            }
          }
          else
          {
            if (f.height <= 24.00000f)
            {
              return 0.32765f;
            }
            else
            {
              return 0.13832f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 19.88031f)
        {
          if (f.var_val <= 204.19312f)
          {
            if (f.total_grad <= 14.54214f)
            {
              return 0.81609f;
            }
            else
            {
              return 0.61364f;
            }
          }
          else
          {
            if (f.std_val <= 16.18143f)
            {
              return 0.44068f;
            }
            else
            {
              return 0.60289f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 130.47860f)
          {
            if (f.width <= 24.00000f)
            {
              return 0.28000f;
            }
            else
            {
              return 0.12136f;
            }
          }
          else
          {
            if (f.diff_horz <= 7.09766f)
            {
              return 0.64583f;
            }
            else
            {
              return 0.70588f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 27.40161f)
    {
      if (f.total_grad <= 16.40487f)
      {
        if (f.std_val <= 26.48776f)
        {
          if (f.mean_gy <= 4.47708f)
          {
            if (f.grad_ratio <= 1.58471f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.94393f;
            }
          }
          else
          {
            if (f.mean_val <= 402.69727f)
            {
              return 0.59633f;
            }
            else
            {
              return 0.88095f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 3.45833f)
          {
            if (f.width <= 24.00000f)
            {
              return 0.77273f;
            }
            else
            {
              return 0.50794f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.57045f;
            }
            else
            {
              return 0.32847f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 34.50000f)
        {
          if (f.diff_horz <= 2.14062f)
          {
            if (f.total_grad <= 20.46667f)
            {
              return 0.39623f;
            }
            else
            {
              return 0.74359f;
            }
          }
          else
          {
            if (f.var_val <= 797.34161f)
            {
              return 0.49638f;
            }
            else
            {
              return 0.23835f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.quad_var <= 588.49478f)
            {
              return 0.71370f;
            }
            else
            {
              return 0.57393f;
            }
          }
          else
          {
            if (f.diff_vert <= 63.62500f)
            {
              return 0.45614f;
            }
            else
            {
              return 0.25926f;
            }
          }
        }
      }
    }
    else
    {
      if (f.grad_ratio <= 19.24036f)
      {
        if (f.total_grad <= 42.12030f)
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 1353.83746f)
            {
              return 0.35860f;
            }
            else
            {
              return 0.15993f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.43411f;
            }
            else
            {
              return 0.12012f;
            }
          }
        }
        else
        {
          if (f.width <= 24.00000f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.10401f;
            }
            else
            {
              return 0.18068f;
            }
          }
          else
          {
            if (f.std_val <= 52.72213f)
            {
              return 0.32727f;
            }
            else
            {
              return 0.01542f;
            }
          }
        }
      }
      else
      {
        if (f.quad_var <= 538.08789f)
        {
          return 1.00000f;
        }
        else
        {
          if (f.diff_horz <= 0.96875f)
          {
            return 0.94545f;
          }
          else
          {
            return 0.80851f;
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_5(const CuFeatures& f)
{
  if (f.std_val <= 28.26832f)
  {
    if (f.var_val <= 225.79353f)
    {
      if (f.log2_w <= 4.50000f)
      {
        if (f.mean_gx <= 3.26875f)
        {
          if (f.total_grad <= 5.98125f)
          {
            if (f.std_val <= 6.34469f)
            {
              return 0.99410f;
            }
            else
            {
              return 0.93460f;
            }
          }
          else
          {
            if (f.diff_vert <= 3.73828f)
            {
              return 0.92994f;
            }
            else
            {
              return 0.85279f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 4.54172f)
          {
            if (f.std_val <= 10.45211f)
            {
              return 0.88431f;
            }
            else
            {
              return 0.75136f;
            }
          }
          else
          {
            if (f.diff_vert <= 3.09375f)
            {
              return 0.97904f;
            }
            else
            {
              return 0.88235f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 3.27967f)
        {
          if (f.mean_gy <= 0.40726f)
          {
            return 0.98592f;
          }
          else
          {
            return 1.00000f;
          }
        }
        else
        {
          if (f.total_grad <= 11.40430f)
          {
            if (f.mean_val <= 714.64844f)
            {
              return 0.81915f;
            }
            else
            {
              return 0.69811f;
            }
          }
          else
          {
            if (f.quad_var <= 5.98251f)
            {
              return 0.98438f;
            }
            else
            {
              return 0.92473f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 19.30647f)
      {
        if (f.diff_horz <= 17.91406f)
        {
          if (f.qp <= 29.50000f)
          {
            if (f.mean_gx <= 9.49859f)
            {
              return 0.49370f;
            }
            else
            {
              return 0.30583f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.51836f)
            {
              return 0.80435f;
            }
            else
            {
              return 0.89302f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 470.10352f)
          {
            if (f.diff_horz <= 22.33203f)
            {
              return 0.84536f;
            }
            else
            {
              return 0.65060f;
            }
          }
          else
          {
            if (f.total_grad <= 14.21169f)
            {
              return 0.95000f;
            }
            else
            {
              return 0.80769f;
            }
          }
        }
      }
      else
      {
        if (f.diff_vert <= 25.92969f)
        {
          if (f.diff_horz <= 24.60547f)
          {
            if (f.qp <= 29.50000f)
            {
              return 0.32124f;
            }
            else
            {
              return 0.71257f;
            }
          }
          else
          {
            if (f.mean_val <= 446.04688f)
            {
              return 0.62614f;
            }
            else
            {
              return 0.80508f;
            }
          }
        }
        else
        {
          if (f.qp <= 29.50000f)
          {
            if (f.mean_val <= 411.28711f)
            {
              return 0.34127f;
            }
            else
            {
              return 0.73793f;
            }
          }
          else
          {
            if (f.var_val <= 695.32416f)
            {
              return 0.94915f;
            }
            else
            {
              return 0.74444f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.qp <= 34.50000f)
    {
      if (f.std_val <= 81.88014f)
      {
        if (f.diff_horz <= 2.19531f)
        {
          if (f.grad_ratio <= 3.51151f)
          {
            if (f.var_val <= 1868.90021f)
            {
              return 0.32812f;
            }
            else
            {
              return 0.13766f;
            }
          }
          else
          {
            if (f.quad_var <= 492.51471f)
            {
              return 0.55752f;
            }
            else
            {
              return 0.83505f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 16.38753f)
          {
            if (f.diff_horz <= 45.22656f)
            {
              return 0.46250f;
            }
            else
            {
              return 0.66346f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.22173f;
            }
            else
            {
              return 0.09091f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 2.55417f)
        {
          if (f.total_grad <= 41.11458f)
          {
            return 0.48780f;
          }
          else
          {
            return 0.92500f;
          }
        }
        else
        {
          if (f.grad_ratio <= 7.67513f)
          {
            if (f.grad_ratio <= 0.19423f)
            {
              return 0.22314f;
            }
            else
            {
              return 0.06878f;
            }
          }
          else
          {
            if (f.total_grad <= 42.57084f)
            {
              return 0.43210f;
            }
            else
            {
              return 0.19143f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 3650.61279f)
      {
        if (f.mean_gy <= 22.50417f)
        {
          if (f.var_val <= 2116.64417f)
          {
            if (f.grad_ratio <= 0.78791f)
            {
              return 0.54644f;
            }
            else
            {
              return 0.67135f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.46301f;
            }
            else
            {
              return 0.26724f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 1.16017f)
          {
            if (f.std_val <= 46.33521f)
            {
              return 0.52786f;
            }
            else
            {
              return 0.36204f;
            }
          }
          else
          {
            return 0.12676f;
          }
        }
      }
      else
      {
        if (f.total_grad <= 52.33716f)
        {
          if (f.width <= 24.00000f)
          {
            if (f.mean_gy <= 5.36062f)
            {
              return 0.61864f;
            }
            else
            {
              return 0.29686f;
            }
          }
          else
          {
            if (f.mean_gy <= 4.19792f)
            {
              return 0.62500f;
            }
            else
            {
              return 0.08889f;
            }
          }
        }
        else
        {
          if (f.std_val <= 115.51409f)
          {
            if (f.mean_gx <= 83.27292f)
            {
              return 0.18243f;
            }
            else
            {
              return 0.68478f;
            }
          }
          else
          {
            if (f.width <= 24.00000f)
            {
              return 0.10588f;
            }
            else
            {
              return 0.01274f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_6(const CuFeatures& f)
{
  if (f.var_val <= 798.74747f)
  {
    if (f.mean_gy <= 3.69687f)
    {
      if (f.var_val <= 66.18396f)
      {
        if (f.qp <= 24.50000f)
        {
          if (f.quad_var <= 3.36789f)
          {
            if (f.mean_gy <= 0.92500f)
            {
              return 0.93182f;
            }
            else
            {
              return 0.99759f;
            }
          }
          else
          {
            if (f.quad_var <= 7.50527f)
            {
              return 0.75591f;
            }
            else
            {
              return 0.88136f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 5.67538f)
          {
            return 1.00000f;
          }
          else
          {
            if (f.diff_vert <= 1.36719f)
            {
              return 0.90625f;
            }
            else
            {
              return 0.98210f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gx <= 3.15833f)
        {
          if (f.diff_vert <= 5.25781f)
          {
            if (f.quad_var <= 68.99585f)
            {
              return 0.84000f;
            }
            else
            {
              return 0.96667f;
            }
          }
          else
          {
            if (f.grad_ratio <= 1.23612f)
            {
              return 0.99219f;
            }
            else
            {
              return 0.89796f;
            }
          }
        }
        else
        {
          if (f.log2_w <= 4.50000f)
          {
            if (f.grad_ratio <= 7.53877f)
            {
              return 0.79694f;
            }
            else
            {
              return 0.95500f;
            }
          }
          else
          {
            if (f.diff_vert <= 10.60156f)
            {
              return 0.85714f;
            }
            else
            {
              return 0.54321f;
            }
          }
        }
      }
    }
    else
    {
      if (f.mean_gx <= 9.55312f)
      {
        if (f.mean_gy <= 13.43958f)
        {
          if (f.mean_gx <= 3.48125f)
          {
            if (f.grad_ratio <= 0.25727f)
            {
              return 0.54839f;
            }
            else
            {
              return 0.84973f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.49604f;
            }
            else
            {
              return 0.84501f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 7.38281f)
          {
            if (f.mean_val <= 507.53711f)
            {
              return 0.59751f;
            }
            else
            {
              return 0.74160f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.55131f)
            {
              return 0.55461f;
            }
            else
            {
              return 0.31579f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.quad_var <= 249.09640f)
          {
            if (f.mean_val <= 662.42188f)
            {
              return 0.25832f;
            }
            else
            {
              return 0.13725f;
            }
          }
          else
          {
            return 0.60000f;
          }
        }
        else
        {
          if (f.diff_vert <= 6.35547f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.72113f;
            }
            else
            {
              return 0.94678f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.71546f;
            }
            else
            {
              return 0.52239f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.mean_gy <= 4.81458f)
    {
      if (f.var_val <= 14153.58350f)
      {
        if (f.std_val <= 105.41959f)
        {
          if (f.mean_val <= 320.20801f)
          {
            if (f.std_val <= 52.89897f)
            {
              return 0.49794f;
            }
            else
            {
              return 0.16949f;
            }
          }
          else
          {
            if (f.mean_gy <= 2.56458f)
            {
              return 0.74956f;
            }
            else
            {
              return 0.46988f;
            }
          }
        }
        else
        {
          if (f.std_val <= 107.44740f)
          {
            return 0.82432f;
          }
          else
          {
            if (f.grad_ratio <= 9.13224f)
            {
              return 0.36986f;
            }
            else
            {
              return 0.92000f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 160.18877f)
        {
          if (f.mean_val <= 485.14844f)
          {
            return 0.27381f;
          }
          else
          {
            return 0.44086f;
          }
        }
        else
        {
          return 0.09333f;
        }
      }
    }
    else
    {
      if (f.total_grad <= 39.03465f)
      {
        if (f.height <= 24.00000f)
        {
          if (f.var_val <= 2238.38623f)
          {
            if (f.diff_vert <= 26.73633f)
            {
              return 0.35633f;
            }
            else
            {
              return 0.49906f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.16218f;
            }
            else
            {
              return 0.40690f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 15.29005f)
          {
            if (f.quad_var <= 795.32281f)
            {
              return 0.20370f;
            }
            else
            {
              return 0.56667f;
            }
          }
          else
          {
            if (f.total_grad <= 26.15591f)
            {
              return 0.14542f;
            }
            else
            {
              return 0.06218f;
            }
          }
        }
      }
      else
      {
        if (f.mean_val <= 233.33887f)
        {
          if (f.mean_gx <= 31.11458f)
          {
            if (f.diff_vert <= 79.00293f)
            {
              return 0.32268f;
            }
            else
            {
              return 0.07407f;
            }
          }
          else
          {
            if (f.std_val <= 64.74976f)
            {
              return 0.31765f;
            }
            else
            {
              return 0.08065f;
            }
          }
        }
        else
        {
          if (f.std_val <= 59.63387f)
          {
            if (f.mean_gx <= 36.21774f)
            {
              return 0.27139f;
            }
            else
            {
              return 0.54079f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.07499f;
            }
            else
            {
              return 0.14303f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_7(const CuFeatures& f)
{
  if (f.std_val <= 28.96155f)
  {
    if (f.var_val <= 208.87040f)
    {
      if (f.std_val <= 8.75050f)
      {
        if (f.std_val <= 4.45238f)
        {
          if (f.mean_val <= 936.59375f)
          {
            if (f.diff_vert <= 2.14453f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.99693f;
            }
          }
          else
          {
            return 0.89610f;
          }
        }
        else
        {
          if (f.grad_ratio <= 1.03241f)
          {
            if (f.std_val <= 7.70556f)
            {
              return 0.96862f;
            }
            else
            {
              return 0.88742f;
            }
          }
          else
          {
            if (f.mean_gy <= 0.75833f)
            {
              return 0.72222f;
            }
            else
            {
              return 0.90407f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 24.50000f)
        {
          if (f.mean_gy <= 3.02083f)
          {
            if (f.var_val <= 118.15697f)
            {
              return 0.54545f;
            }
            else
            {
              return 0.84729f;
            }
          }
          else
          {
            if (f.mean_gy <= 8.16667f)
            {
              return 0.43161f;
            }
            else
            {
              return 0.64486f;
            }
          }
        }
        else
        {
          if (f.height <= 24.00000f)
          {
            if (f.mean_gy <= 1.82917f)
            {
              return 0.67647f;
            }
            else
            {
              return 0.89780f;
            }
          }
          else
          {
            if (f.quad_var <= 29.79203f)
            {
              return 0.72727f;
            }
            else
            {
              return 0.86301f;
            }
          }
        }
      }
    }
    else
    {
      if (f.diff_horz <= 18.80664f)
      {
        if (f.total_grad <= 22.42500f)
        {
          if (f.var_val <= 508.58444f)
          {
            if (f.mean_val <= 450.20312f)
            {
              return 0.60183f;
            }
            else
            {
              return 0.69170f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.29284f;
            }
            else
            {
              return 0.65607f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 1.17897f)
          {
            if (f.diff_horz <= 2.07422f)
            {
              return 0.64809f;
            }
            else
            {
              return 0.51992f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.16292f;
            }
            else
            {
              return 0.55333f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 473.73441f)
        {
          if (f.mean_gy <= 4.56458f)
          {
            if (f.mean_val <= 520.65430f)
            {
              return 0.88421f;
            }
            else
            {
              return 0.95794f;
            }
          }
          else
          {
            if (f.mean_gy <= 6.62292f)
            {
              return 0.67424f;
            }
            else
            {
              return 0.81092f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 29.73242f)
          {
            if (f.total_grad <= 10.87708f)
            {
              return 0.79365f;
            }
            else
            {
              return 0.50000f;
            }
          }
          else
          {
            if (f.mean_gy <= 5.73125f)
            {
              return 0.93651f;
            }
            else
            {
              return 0.68534f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.std_val <= 64.86427f)
    {
      if (f.var_val <= 1989.69238f)
      {
        if (f.qp <= 34.50000f)
        {
          if (f.mean_gy <= 4.04375f)
          {
            if (f.quad_var <= 733.17783f)
            {
              return 0.57407f;
            }
            else
            {
              return 0.92982f;
            }
          }
          else
          {
            if (f.quad_var <= 429.28659f)
            {
              return 0.24323f;
            }
            else
            {
              return 0.42921f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 286.13574f)
          {
            if (f.quad_var <= 841.91666f)
            {
              return 0.73629f;
            }
            else
            {
              return 0.48000f;
            }
          }
          else
          {
            if (f.quad_var <= 633.63202f)
            {
              return 0.52657f;
            }
            else
            {
              return 0.84270f;
            }
          }
        }
      }
      else
      {
        if (f.diff_horz <= 1.26367f)
        {
          if (f.mean_gx <= 21.48081f)
          {
            if (f.mean_gy <= 5.71042f)
            {
              return 0.79433f;
            }
            else
            {
              return 0.14925f;
            }
          }
          else
          {
            if (f.mean_val <= 318.87891f)
            {
              return 0.46000f;
            }
            else
            {
              return 0.15873f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 1419.77844f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.19473f;
            }
            else
            {
              return 0.36496f;
            }
          }
          else
          {
            if (f.diff_horz <= 36.48438f)
            {
              return 0.28178f;
            }
            else
            {
              return 0.44415f;
            }
          }
        }
      }
    }
    else
    {
      if (f.diff_horz <= 2.89258f)
      {
        if (f.mean_gy <= 2.73646f)
        {
          if (f.diff_horz <= 1.07422f)
          {
            if (f.std_val <= 107.15532f)
            {
              return 0.99091f;
            }
            else
            {
              return 0.93478f;
            }
          }
          else
          {
            if (f.diff_vert <= 110.23438f)
            {
              return 0.94805f;
            }
            else
            {
              return 0.59722f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 6.27500f)
          {
            if (f.mean_val <= 468.07031f)
            {
              return 0.53636f;
            }
            else
            {
              return 0.29134f;
            }
          }
          else
          {
            if (f.total_grad <= 139.14583f)
            {
              return 0.09964f;
            }
            else
            {
              return 0.33333f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 13283.07617f)
        {
          if (f.mean_gx <= 83.42292f)
          {
            if (f.mean_gy <= 4.17204f)
            {
              return 0.38941f;
            }
            else
            {
              return 0.13153f;
            }
          }
          else
          {
            if (f.var_val <= 10930.23828f)
            {
              return 0.72603f;
            }
            else
            {
              return 0.49714f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 42.06462f)
          {
            if (f.mean_gy <= 25.28931f)
            {
              return 0.11718f;
            }
            else
            {
              return 0.29231f;
            }
          }
          else
          {
            if (f.mean_gx <= 9.22292f)
            {
              return 0.26463f;
            }
            else
            {
              return 0.06218f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_8(const CuFeatures& f)
{
  if (f.total_grad <= 26.28364f)
  {
    if (f.total_grad <= 14.86035f)
    {
      if (f.qp <= 29.50000f)
      {
        if (f.total_grad <= 7.53804f)
        {
          if (f.var_val <= 23.04492f)
          {
            if (f.quad_var <= 3.38849f)
            {
              return 0.99870f;
            }
            else
            {
              return 0.94146f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.85731f;
            }
            else
            {
              return 0.60274f;
            }
          }
        }
        else
        {
          if (f.std_val <= 10.46843f)
          {
            if (f.std_val <= 7.32307f)
            {
              return 0.87417f;
            }
            else
            {
              return 0.70588f;
            }
          }
          else
          {
            if (f.mean_gy <= 3.32897f)
            {
              return 0.73885f;
            }
            else
            {
              return 0.46123f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 16.59740f)
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 108.52448f)
            {
              return 0.98280f;
            }
            else
            {
              return 0.88063f;
            }
          }
          else
          {
            if (f.std_val <= 11.85866f)
            {
              return 0.99402f;
            }
            else
            {
              return 0.97126f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 149.83246f)
          {
            if (f.grad_ratio <= 1.95358f)
            {
              return 0.67890f;
            }
            else
            {
              return 0.82400f;
            }
          }
          else
          {
            if (f.quad_var <= 316.29163f)
            {
              return 0.90000f;
            }
            else
            {
              return 0.75787f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 708.81427f)
      {
        if (f.qp <= 29.50000f)
        {
          if (f.std_val <= 14.46838f)
          {
            if (f.std_val <= 13.82539f)
            {
              return 0.77850f;
            }
            else
            {
              return 0.61538f;
            }
          }
          else
          {
            if (f.std_val <= 19.41440f)
            {
              return 0.46263f;
            }
            else
            {
              return 0.33462f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.mean_gx <= 13.36048f)
            {
              return 0.68713f;
            }
            else
            {
              return 0.90840f;
            }
          }
          else
          {
            if (f.std_val <= 18.05870f)
            {
              return 0.99362f;
            }
            else
            {
              return 0.90188f;
            }
          }
        }
      }
      else
      {
        if (f.std_val <= 40.56447f)
        {
          if (f.var_val <= 898.02704f)
          {
            if (f.diff_horz <= 19.02344f)
            {
              return 0.39362f;
            }
            else
            {
              return 0.60870f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.27325f;
            }
            else
            {
              return 0.56031f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 20.64567f)
          {
            if (f.grad_ratio <= 2.89832f)
            {
              return 0.26772f;
            }
            else
            {
              return 0.43727f;
            }
          }
          else
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.53226f;
            }
            else
            {
              return 0.83221f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 48.92292f)
    {
      if (f.mean_gy <= 2.80726f)
      {
        if (f.mean_gx <= 40.79688f)
        {
          if (f.diff_vert <= 45.64258f)
          {
            return 0.71429f;
          }
          else
          {
            return 0.41096f;
          }
        }
        else
        {
          if (f.mean_val <= 324.19531f)
          {
            if (f.diff_horz <= 1.26758f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.93023f;
            }
          }
          else
          {
            return 0.88235f;
          }
        }
      }
      else
      {
        if (f.width <= 24.00000f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.std_val <= 36.29853f)
            {
              return 0.48934f;
            }
            else
            {
              return 0.23510f;
            }
          }
          else
          {
            if (f.var_val <= 682.87170f)
            {
              return 0.54412f;
            }
            else
            {
              return 0.08682f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 14.08301f)
          {
            if (f.std_val <= 29.36684f)
            {
              return 0.58025f;
            }
            else
            {
              return 0.12291f;
            }
          }
          else
          {
            if (f.grad_ratio <= 0.17774f)
            {
              return 0.17778f;
            }
            else
            {
              return 0.03133f;
            }
          }
        }
      }
    }
    else
    {
      if (f.quad_var <= 1331.46851f)
      {
        if (f.var_val <= 2780.25623f)
        {
          if (f.mean_gx <= 29.95833f)
          {
            if (f.var_val <= 2366.97388f)
            {
              return 0.39817f;
            }
            else
            {
              return 0.21963f;
            }
          }
          else
          {
            if (f.grad_ratio <= 1.32091f)
            {
              return 0.58663f;
            }
            else
            {
              return 0.23288f;
            }
          }
        }
        else
        {
          if (f.width <= 24.00000f)
          {
            if (f.total_grad <= 126.53068f)
            {
              return 0.17242f;
            }
            else
            {
              return 0.39964f;
            }
          }
          else
          {
            if (f.total_grad <= 54.56882f)
            {
              return 0.11650f;
            }
            else
            {
              return 0.02259f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 6751.87061f)
        {
          if (f.quad_var <= 1483.46674f)
          {
            if (f.mean_val <= 267.00391f)
            {
              return 0.25806f;
            }
            else
            {
              return 0.02759f;
            }
          }
          else
          {
            if (f.qp <= 24.50000f)
            {
              return 0.11050f;
            }
            else
            {
              return 0.27129f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 9.29792f)
          {
            if (f.quad_var <= 5506.56519f)
            {
              return 0.40994f;
            }
            else
            {
              return 0.19672f;
            }
          }
          else
          {
            if (f.qp <= 34.50000f)
            {
              return 0.05342f;
            }
            else
            {
              return 0.10085f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_9(const CuFeatures& f)
{
  if (f.total_grad <= 26.16042f)
  {
    if (f.quad_var <= 12.12075f)
    {
      if (f.mean_gy <= 3.04301f)
      {
        if (f.grad_ratio <= 1.42393f)
        {
          if (f.mean_val <= 605.56641f)
          {
            if (f.var_val <= 11.45679f)
            {
              return 0.99943f;
            }
            else
            {
              return 0.98329f;
            }
          }
          else
          {
            if (f.mean_gx <= 2.14167f)
            {
              return 0.96296f;
            }
            else
            {
              return 0.87500f;
            }
          }
        }
        else
        {
          if (f.mean_val <= 461.58398f)
          {
            return 0.71698f;
          }
          else
          {
            if (f.diff_horz <= 0.89844f)
            {
              return 0.98235f;
            }
            else
            {
              return 0.88679f;
            }
          }
        }
      }
      else
      {
        if (f.mean_gy <= 11.17083f)
        {
          if (f.diff_vert <= 0.90234f)
          {
            if (f.mean_gx <= 7.78125f)
            {
              return 0.60145f;
            }
            else
            {
              return 0.93443f;
            }
          }
          else
          {
            if (f.var_val <= 293.55998f)
            {
              return 0.85608f;
            }
            else
            {
              return 0.56667f;
            }
          }
        }
        else
        {
          if (f.std_val <= 16.67480f)
          {
            if (f.diff_horz <= 3.04688f)
            {
              return 0.85393f;
            }
            else
            {
              return 0.56716f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.26829f;
            }
            else
            {
              return 0.83871f;
            }
          }
        }
      }
    }
    else
    {
      if (f.quad_var <= 179.40009f)
      {
        if (f.mean_gx <= 4.04375f)
        {
          if (f.grad_ratio <= 0.41491f)
          {
            if (f.std_val <= 19.40766f)
            {
              return 0.69027f;
            }
            else
            {
              return 0.54913f;
            }
          }
          else
          {
            if (f.mean_gy <= 3.97500f)
            {
              return 0.89026f;
            }
            else
            {
              return 0.74615f;
            }
          }
        }
        else
        {
          if (f.qp <= 29.50000f)
          {
            if (f.std_val <= 19.42087f)
            {
              return 0.54171f;
            }
            else
            {
              return 0.28911f;
            }
          }
          else
          {
            if (f.var_val <= 506.71365f)
            {
              return 0.85751f;
            }
            else
            {
              return 0.57362f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 792.33463f)
        {
          if (f.var_val <= 670.96655f)
          {
            if (f.grad_ratio <= 1.93847f)
            {
              return 0.73697f;
            }
            else
            {
              return 0.88535f;
            }
          }
          else
          {
            if (f.quad_var <= 439.91943f)
            {
              return 0.52575f;
            }
            else
            {
              return 0.82927f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 3.73763f)
          {
            if (f.diff_vert <= 29.21094f)
            {
              return 0.22642f;
            }
            else
            {
              return 0.68156f;
            }
          }
          else
          {
            if (f.total_grad <= 13.77755f)
            {
              return 0.62772f;
            }
            else
            {
              return 0.34437f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.total_grad <= 43.14792f)
    {
      if (f.width <= 24.00000f)
      {
        if (f.aspect_ratio <= 0.75000f)
        {
          if (f.std_val <= 28.83405f)
          {
            return 0.57534f;
          }
          else
          {
            if (f.grad_ratio <= 6.03833f)
            {
              return 0.07549f;
            }
            else
            {
              return 0.52941f;
            }
          }
        }
        else
        {
          if (f.std_val <= 31.93898f)
          {
            if (f.mean_gx <= 21.12292f)
            {
              return 0.55263f;
            }
            else
            {
              return 0.26582f;
            }
          }
          else
          {
            if (f.mean_gx <= 36.67083f)
            {
              return 0.26471f;
            }
            else
            {
              return 0.66146f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 34.50000f)
        {
          if (f.std_val <= 37.95834f)
          {
            if (f.mean_gx <= 14.61391f)
            {
              return 0.50000f;
            }
            else
            {
              return 0.01724f;
            }
          }
          else
          {
            if (f.diff_horz <= 1.52539f)
            {
              return 0.12766f;
            }
            else
            {
              return 0.02461f;
            }
          }
        }
        else
        {
          if (f.diff_horz <= 13.91699f)
          {
            if (f.std_val <= 47.36307f)
            {
              return 0.59259f;
            }
            else
            {
              return 0.24038f;
            }
          }
          else
          {
            if (f.mean_gx <= 10.71069f)
            {
              return 0.32075f;
            }
            else
            {
              return 0.08796f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 4387.97949f)
      {
        if (f.grad_ratio <= 1.14512f)
        {
          if (f.std_val <= 50.44963f)
          {
            if (f.total_grad <= 45.16240f)
            {
              return 0.14595f;
            }
            else
            {
              return 0.47510f;
            }
          }
          else
          {
            if (f.diff_horz <= 59.72656f)
            {
              return 0.25044f;
            }
            else
            {
              return 0.53514f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 1.56815f)
          {
            if (f.diff_vert <= 43.60156f)
            {
              return 0.17865f;
            }
            else
            {
              return 0.38462f;
            }
          }
          else
          {
            if (f.quad_var <= 635.15649f)
            {
              return 0.08683f;
            }
            else
            {
              return 0.18750f;
            }
          }
        }
      }
      else
      {
        if (f.width <= 24.00000f)
        {
          if (f.height <= 24.00000f)
          {
            if (f.std_val <= 111.14309f)
            {
              return 0.16410f;
            }
            else
            {
              return 0.08801f;
            }
          }
          else
          {
            if (f.mean_val <= 494.50098f)
            {
              return 0.05044f;
            }
            else
            {
              return 0.00717f;
            }
          }
        }
        else
        {
          if (f.diff_vert <= 53.59570f)
          {
            if (f.grad_ratio <= 0.16966f)
            {
              return 0.29508f;
            }
            else
            {
              return 0.01502f;
            }
          }
          else
          {
            if (f.quad_var <= 4361.28320f)
            {
              return 0.01418f;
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
inline float predictNoSplitTree_10(const CuFeatures& f)
{
  if (f.var_val <= 1109.82794f)
  {
    if (f.total_grad <= 8.52876f)
    {
      if (f.std_val <= 6.35390f)
      {
        if (f.total_grad <= 5.83750f)
        {
          if (f.diff_horz <= 4.01953f)
          {
            if (f.mean_gx <= 3.11042f)
            {
              return 0.99414f;
            }
            else
            {
              return 0.89796f;
            }
          }
          else
          {
            if (f.diff_horz <= 5.46484f)
            {
              return 0.94286f;
            }
            else
            {
              return 1.00000f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 2.84792f)
          {
            if (f.total_grad <= 6.45806f)
            {
              return 0.68627f;
            }
            else
            {
              return 0.87037f;
            }
          }
          else
          {
            if (f.quad_var <= 5.28487f)
            {
              return 0.97674f;
            }
            else
            {
              return 1.00000f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 6.89698f)
        {
          if (f.total_grad <= 5.85349f)
          {
            if (f.mean_gy <= 2.75833f)
            {
              return 0.89415f;
            }
            else
            {
              return 0.97333f;
            }
          }
          else
          {
            if (f.mean_val <= 216.40625f)
            {
              return 0.74419f;
            }
            else
            {
              return 0.90345f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 2.26667f)
          {
            return 0.57143f;
          }
          else
          {
            if (f.mean_val <= 200.60156f)
            {
              return 0.65306f;
            }
            else
            {
              return 0.86667f;
            }
          }
        }
      }
    }
    else
    {
      if (f.var_val <= 290.48784f)
      {
        if (f.grad_ratio <= 2.78280f)
        {
          if (f.mean_gx <= 10.63229f)
          {
            if (f.total_grad <= 10.58750f)
            {
              return 0.66365f;
            }
            else
            {
              return 0.74076f;
            }
          }
          else
          {
            if (f.std_val <= 14.71405f)
            {
              return 0.44643f;
            }
            else
            {
              return 0.62092f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 9.45833f)
          {
            return 0.63333f;
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.86898f;
            }
            else
            {
              return 0.98034f;
            }
          }
        }
      }
      else
      {
        if (f.qp <= 29.50000f)
        {
          if (f.total_grad <= 13.79375f)
          {
            if (f.mean_val <= 190.37500f)
            {
              return 0.18627f;
            }
            else
            {
              return 0.60304f;
            }
          }
          else
          {
            if (f.diff_vert <= 5.37891f)
            {
              return 0.25506f;
            }
            else
            {
              return 0.33573f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.var_val <= 716.62085f)
            {
              return 0.67035f;
            }
            else
            {
              return 0.45095f;
            }
          }
          else
          {
            if (f.var_val <= 580.24490f)
            {
              return 0.92358f;
            }
            else
            {
              return 0.76796f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.std_val <= 64.15285f)
    {
      if (f.total_grad <= 16.32500f)
      {
        if (f.quad_var <= 606.67270f)
        {
          if (f.total_grad <= 14.74785f)
          {
            return 0.41176f;
          }
          else
          {
            return 0.23077f;
          }
        }
        else
        {
          if (f.qp <= 24.50000f)
          {
            if (f.mean_val <= 391.44727f)
            {
              return 0.33333f;
            }
            else
            {
              return 0.57282f;
            }
          }
          else
          {
            if (f.mean_val <= 775.24219f)
            {
              return 0.69451f;
            }
            else
            {
              return 0.97368f;
            }
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 13.17207f)
        {
          if (f.qp <= 34.50000f)
          {
            if (f.mean_gx <= 36.65417f)
            {
              return 0.21927f;
            }
            else
            {
              return 0.40896f;
            }
          }
          else
          {
            if (f.std_val <= 47.51230f)
            {
              return 0.59134f;
            }
            else
            {
              return 0.38927f;
            }
          }
        }
        else
        {
          return 0.93333f;
        }
      }
    }
    else
    {
      if (f.mean_gy <= 3.31875f)
      {
        if (f.mean_val <= 472.41406f)
        {
          if (f.quad_var <= 537.42508f)
          {
            if (f.var_val <= 7586.00952f)
            {
              return 1.00000f;
            }
            else
            {
              return 0.73438f;
            }
          }
          else
          {
            if (f.diff_horz <= 2.91406f)
            {
              return 0.85484f;
            }
            else
            {
              return 0.49524f;
            }
          }
        }
        else
        {
          if (f.grad_ratio <= 11.19617f)
          {
            if (f.std_val <= 73.29837f)
            {
              return 0.22917f;
            }
            else
            {
              return 0.50781f;
            }
          }
          else
          {
            return 0.14286f;
          }
        }
      }
      else
      {
        if (f.var_val <= 14493.02002f)
        {
          if (f.mean_gx <= 83.44046f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.10809f;
            }
            else
            {
              return 0.21009f;
            }
          }
          else
          {
            if (f.quad_var <= 1796.92560f)
            {
              return 0.63073f;
            }
            else
            {
              return 0.27174f;
            }
          }
        }
        else
        {
          if (f.mean_gy <= 8.59167f)
          {
            if (f.std_val <= 153.86021f)
            {
              return 0.24869f;
            }
            else
            {
              return 0.08333f;
            }
          }
          else
          {
            if (f.var_val <= 33045.43750f)
            {
              return 0.07788f;
            }
            else
            {
              return 0.03689f;
            }
          }
        }
      }
    }
  }
}
inline float predictNoSplitTree_11(const CuFeatures& f)
{
  if (f.mean_gx <= 12.00208f)
  {
    if (f.var_val <= 697.83755f)
    {
      if (f.mean_gy <= 3.68750f)
      {
        if (f.std_val <= 8.13534f)
        {
          if (f.mean_val <= 887.53906f)
          {
            if (f.std_val <= 4.79361f)
            {
              return 0.99809f;
            }
            else
            {
              return 0.93969f;
            }
          }
          else
          {
            if (f.mean_val <= 898.05469f)
            {
              return 0.65517f;
            }
            else
            {
              return 0.95890f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 5.86458f)
          {
            if (f.mean_gx <= 2.71250f)
            {
              return 0.96795f;
            }
            else
            {
              return 0.86667f;
            }
          }
          else
          {
            if (f.grad_ratio <= 4.34144f)
            {
              return 0.80785f;
            }
            else
            {
              return 0.62857f;
            }
          }
        }
      }
      else
      {
        if (f.var_val <= 204.05597f)
        {
          if (f.mean_val <= 608.92480f)
          {
            if (f.mean_gx <= 9.63542f)
            {
              return 0.83685f;
            }
            else
            {
              return 0.57143f;
            }
          }
          else
          {
            if (f.qp <= 29.50000f)
            {
              return 0.44882f;
            }
            else
            {
              return 0.95283f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 164.78409f)
          {
            if (f.quad_var <= 69.20522f)
            {
              return 0.61951f;
            }
            else
            {
              return 0.55530f;
            }
          }
          else
          {
            if (f.mean_gy <= 4.47708f)
            {
              return 0.91071f;
            }
            else
            {
              return 0.68251f;
            }
          }
        }
      }
    }
    else
    {
      if (f.std_val <= 42.02569f)
      {
        if (f.qp <= 29.50000f)
        {
          if (f.total_grad <= 13.74167f)
          {
            if (f.diff_vert <= 39.54688f)
            {
              return 0.51445f;
            }
            else
            {
              return 0.77333f;
            }
          }
          else
          {
            if (f.qp <= 24.50000f)
            {
              return 0.20033f;
            }
            else
            {
              return 0.32516f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 16.38753f)
          {
            if (f.quad_var <= 514.06055f)
            {
              return 0.65254f;
            }
            else
            {
              return 0.87562f;
            }
          }
          else
          {
            if (f.quad_var <= 372.31940f)
            {
              return 0.45101f;
            }
            else
            {
              return 0.64045f;
            }
          }
        }
      }
      else
      {
        if (f.quad_var <= 810.53076f)
        {
          if (f.var_val <= 7255.09766f)
          {
            if (f.qp <= 34.50000f)
            {
              return 0.14973f;
            }
            else
            {
              return 0.34483f;
            }
          }
          else
          {
            if (f.log2_h <= 4.50000f)
            {
              return 0.12222f;
            }
            else
            {
              return 0.00000f;
            }
          }
        }
        else
        {
          if (f.qp <= 34.50000f)
          {
            if (f.mean_gy <= 4.03750f)
            {
              return 0.61538f;
            }
            else
            {
              return 0.21501f;
            }
          }
          else
          {
            if (f.var_val <= 4249.56030f)
            {
              return 0.62171f;
            }
            else
            {
              return 0.37037f;
            }
          }
        }
      }
    }
  }
  else
  {
    if (f.var_val <= 3539.17529f)
    {
      if (f.log2_h <= 4.50000f)
      {
        if (f.grad_ratio <= 7.36206f)
        {
          if (f.var_val <= 930.67212f)
          {
            if (f.mean_val <= 504.17969f)
            {
              return 0.46363f;
            }
            else
            {
              return 0.57961f;
            }
          }
          else
          {
            if (f.total_grad <= 64.01442f)
            {
              return 0.30915f;
            }
            else
            {
              return 0.50459f;
            }
          }
        }
        else
        {
          if (f.quad_var <= 9.74072f)
          {
            if (f.mean_val <= 884.07812f)
            {
              return 0.90000f;
            }
            else
            {
              return 0.98026f;
            }
          }
          else
          {
            if (f.grad_ratio <= 11.20469f)
            {
              return 0.52475f;
            }
            else
            {
              return 0.77358f;
            }
          }
        }
      }
      else
      {
        if (f.total_grad <= 23.08649f)
        {
          if (f.diff_horz <= 2.55469f)
          {
            return 0.84146f;
          }
          else
          {
            if (f.mean_val <= 377.06055f)
            {
              return 0.06000f;
            }
            else
            {
              return 0.56863f;
            }
          }
        }
        else
        {
          if (f.total_grad <= 63.17282f)
          {
            if (f.mean_gy <= 14.09980f)
            {
              return 0.18410f;
            }
            else
            {
              return 0.07589f;
            }
          }
          else
          {
            return 0.33333f;
          }
        }
      }
    }
    else
    {
      if (f.grad_ratio <= 5.58381f)
      {
        if (f.var_val <= 12124.16016f)
        {
          if (f.log2_h <= 4.50000f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.17771f;
            }
            else
            {
              return 0.05147f;
            }
          }
          else
          {
            if (f.diff_horz <= 6.73828f)
            {
              return 0.13402f;
            }
            else
            {
              return 0.04053f;
            }
          }
        }
        else
        {
          if (f.mean_gx <= 96.99479f)
          {
            if (f.log2_w <= 4.50000f)
            {
              return 0.06586f;
            }
            else
            {
              return 0.00883f;
            }
          }
          else
          {
            if (f.mean_val <= 616.93164f)
            {
              return 0.14135f;
            }
            else
            {
              return 0.01111f;
            }
          }
        }
      }
      else
      {
        if (f.diff_vert <= 148.62891f)
        {
          if (f.total_grad <= 26.13831f)
          {
            if (f.mean_gy <= 2.30632f)
            {
              return 0.86000f;
            }
            else
            {
              return 0.53125f;
            }
          }
          else
          {
            if (f.diff_horz <= 1.68359f)
            {
              return 0.67857f;
            }
            else
            {
              return 0.27052f;
            }
          }
        }
        else
        {
          if (f.std_val <= 117.91172f)
          {
            return 0.45833f;
          }
          else
          {
            if (f.total_grad <= 73.13985f)
            {
              return 0.19619f;
            }
            else
            {
              return 0.01493f;
            }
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
  if (f.std_val <= 28.98044f)
  {
    if (f.mean_gy <= 3.66801f)
    {
      if (f.diff_vert <= 3.10156f)
      {
        return 0; // mode: NO_SPLIT
      }
      else
      {
        if (f.qp <= 24.50000f)
        {
          if (f.total_grad <= 5.38495f)
          {
            return 0; // mode: NO_SPLIT
          }
          else
          {
            if (f.mean_val <= 485.96582f)
            {
              if (f.total_grad <= 7.65040f)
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
              if (f.var_val <= 529.85687f)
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
    else
    {
      if (f.qp <= 29.50000f)
      {
        if (f.mean_gx <= 9.50833f)
        {
          if (f.std_val <= 14.45235f)
          {
            if (f.qp <= 24.50000f)
            {
              if (f.mean_val <= 588.08105f)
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
          if (f.grad_ratio <= 0.82586f)
          {
            if (f.quad_var <= 51.50378f)
            {
              if (f.std_val <= 18.45046f)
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
              if (f.mean_val <= 448.79688f)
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
            if (f.grad_ratio <= 1.51436f)
            {
              if (f.mean_val <= 852.33887f)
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
              if (f.mean_val <= 395.83984f)
              {
                return 5; // mode: TTV
              }
              else
              {
                return 0; // mode: NO_SPLIT
              }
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
  else
  {
    if (f.grad_ratio <= 1.09398f)
    {
      if (f.std_val <= 64.15285f)
      {
        if (f.qp <= 34.50000f)
        {
          if (f.grad_ratio <= 0.74097f)
          {
            if (f.total_grad <= 16.38958f)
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
            if (f.aspect_ratio <= 0.75000f)
            {
              return 2; // mode: BTH
            }
            else
            {
              if (f.log2_w <= 4.50000f)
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
          if (f.var_val <= 1989.69238f)
          {
            if (f.diff_vert <= 21.76953f)
            {
              if (f.log2_h <= 4.50000f)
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
              return 0; // mode: NO_SPLIT
            }
          }
          else
          {
            return 0; // mode: NO_SPLIT
          }
        }
      }
      else
      {
        if (f.grad_ratio <= 0.69038f)
        {
          if (f.mean_gx <= 10.21875f)
          {
            if (f.qp <= 34.50000f)
            {
              return 2; // mode: BTH
            }
            else
            {
              if (f.mean_gx <= 5.54167f)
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
            if (f.width <= 24.00000f)
            {
              return 2; // mode: BTH
            }
            else
            {
              if (f.height <= 24.00000f)
              {
                return 3; // mode: BTV
              }
              else
              {
                return 1; // mode: QT
              }
            }
          }
        }
        else
        {
          if (f.aspect_ratio <= 1.50000f)
          {
            if (f.width <= 24.00000f)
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
            if (f.mean_gy <= 32.94167f)
            {
              return 3; // mode: BTV
            }
            else
            {
              if (f.diff_vert <= 93.51758f)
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
    }
    else
    {
      if (f.mean_gy <= 4.81458f)
      {
        if (f.mean_gy <= 2.56458f)
        {
          if (f.diff_horz <= 2.19922f)
          {
            return 0; // mode: NO_SPLIT
          }
          else
          {
            if (f.grad_ratio <= 10.74304f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.std_val <= 76.78172f)
              {
                return 3; // mode: BTV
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
          if (f.qp <= 29.50000f)
          {
            if (f.mean_gx <= 14.30417f)
            {
              if (f.mean_gy <= 3.77500f)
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
              return 3; // mode: BTV
            }
          }
          else
          {
            if (f.total_grad <= 16.25699f)
            {
              return 0; // mode: NO_SPLIT
            }
            else
            {
              if (f.var_val <= 26172.47949f)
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
      }
      else
      {
        if (f.height <= 24.00000f)
        {
          if (f.std_val <= 45.79915f)
          {
            if (f.qp <= 34.50000f)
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
            if (f.width <= 24.00000f)
            {
              return 3; // mode: BTV
            }
            else
            {
              if (f.mean_gx <= 32.48891f)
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
          if (f.width <= 24.00000f)
          {
            if (f.grad_ratio <= 1.77252f)
            {
              return 2; // mode: BTH
            }
            else
            {
              if (f.total_grad <= 126.32880f)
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
            if (f.mean_gy <= 16.94052f)
            {
              if (f.mean_gy <= 9.83669f)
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
              return 1; // mode: QT
            }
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
