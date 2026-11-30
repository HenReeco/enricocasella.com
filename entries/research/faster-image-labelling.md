---
title: Faster image labelling for livestock
summary: Outlining animals by hand is the slowest part of building a vision model. This pipeline lets a general-purpose model do the first pass and a person correct it.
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

Small models matter on a farm, where the computer is often a low-cost device in the barn.
