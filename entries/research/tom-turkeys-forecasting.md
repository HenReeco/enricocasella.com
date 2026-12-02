---
title: Computer vision forecasting of body and carcass weight in tom turkeys
summary: Overhead RGB-D imaging is used to estimate current body weight, forecast body weight up to three weeks ahead, and predict chilled carcass weight in individual tom turkeys.
theme: weight
status: published
order: 1
video: toms/outlines.mp4
video_caption: Overhead video of turkeys. Each bird is outlined and labelled with an estimated weight in kilograms.
image: toms/segmentation.webp
image_alt: Overhead depth-camera view of turkeys, several of them highlighted in green by the model
result: Three-week forecasts were off by about 7% on average (MAPE 7.15%).
result_source: Molins and Casella, Frontiers in Animal Science, 2026. 30 tom turkeys, leave-one-animal-out cross-validation.
---
Thirty tom turkeys housed together were filmed from above with a color and depth camera from day 37 to day 133 of age. Each bird was weighed by hand five times a week to provide reference weights.

The model first separates each bird from the rest of the flock, then predicts three things from the image:

- **Weight today:** R² 0.96, mean absolute percentage error (MAPE) 7.39%.
- **Weight up to three weeks ahead:** MAPE 7.15%.
- **Chilled carcass weight:** MAPE 7.53%.

Weight forecasts support the planning of feeding programs and processing dates before birds reach market weight.

![Overhead view with several turkeys highlighted in green](toms/segmentation.webp "Every bird is separated from the flock in the overhead frame.")
![A turkey standing in a bin on a scale](toms/weighing.webp "Manual weighing provided the reference weights.")

The images, masks, body weights and carcass measurements are public in the Penn State Data Commons.
