---
title: Body weight of turkey hens from overhead depth cameras
summary: A depth camera on the ceiling measures each hen's shape from above and estimates her weight without anyone handling her.
theme: weight
status: published
order: 2
image: hens/boxes.webp
image_alt: Overhead camera view of turkey hens, each marked with a box by the detection model
result: R² of 0.98 for body weight in hens from 1.5 to 12 kg.
result_source: Palazzetti, Molins and Casella, DCOSS-IoT 2026. 28 individually tracked hens.
---
Farms usually weigh a sample of birds together and work with the average, which hides the differences between individual birds. This study followed a flock of 29 Nicholas Select turkey hens from 39 to 105 days of age. A color and depth camera recorded the pen from above, and every hen was weighed by hand three times a week.

The software finds each hen in the frame, measures her from keypoints along the back and from the 3D shape of her body, and passes those measurements to a machine learning model that estimates weight.

![Research pen with turkey hens seen from the doorway](hens/pen.webp "The research pen. The camera is mounted on the ceiling.")
![The same pen shown as a depth map](hens/depth.webp "Depth map of hens seen from above.")
![Hens marked with boxes and confidence scores](hens/boxes.webp "Each hen detected by the model.")
![Lines across a hen's body marking its widths](hens/keypoints-outline.webp "Body outline and widths.")

A follow-up paper made the pipeline lighter to run. It describes each bird with 41 shape and depth measurements and tests how much accuracy is lost when a smaller, faster model does the outlining.
