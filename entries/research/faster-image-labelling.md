---
title: Semi-automated segmentation annotation for livestock imagery
summary: A foundation segmentation model generates candidate masks that an annotator verifies, reducing the manual effort needed to train lightweight segmentation models.
theme: tools
status: published
order: 2
image: tools/calfnet.jpg
image_alt: Screen of a tool for outlining calves in images
video: tools/calfnet.mp4
video_caption: CalfNet, the lab's tool for labelling calf images.
result: Small models reached up to 0.98 IoU while being up to 540 times smaller.
result_source: Palazzetti, Chen and Casella, DCOSS-IoT, 2026. Drone images of calves.
---
A general-purpose segmentation model proposes an outline for each animal, a person accepts or corrects it in a simple tool, and the corrected outlines train a small model built for that one job.

On drone images of calves, the general-purpose model alone found most animals (recall 71.53%) but drew many wrong outlines (precision 15.56%), so the human check is needed. After training on a subset of checked outlines, four small models reached up to 0.98 IoU, close to what full manual labelling gives.

Lightweight models are suited to deployment on low-cost edge devices in the barn.
