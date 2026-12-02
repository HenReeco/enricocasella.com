---
title: Open source data and code
summary: Annotated datasets and annotation tools from the lab, free to download, benchmark against and build on.
theme: tools
status: published
order: 1
image: general/turkey-in-pen.webp
image_alt: A white turkey walking in a research pen with the flock behind it
video: tools/calfnet.mp4
video_caption: CalfNet, the annotation tool in our semi-automated labelling pipeline.
---
Annotated image datasets of livestock are scarce. The datasets below are publicly available for training and benchmarking.

## Datasets

**Aerial turkey behavior dataset.** 2,388 drone images of 160 tom turkeys between 5 and 32 days of age. Every bird is boxed and labelled with one of eight behaviors: feeding, drinking, sitting, standing, perching, huddling, wing flapping, and dead. Labels are in YOLO format. Published in *Scientific Data*. [Read the data paper](https://doi.org/10.1038/s41597-026-08245-5)

**Turkey RGB-D body and carcass weight dataset.** Paired color and depth images of 30 individually identified male turkeys from 37 to 133 days of age, with outlines of each bird, body weights from manual weighing, and carcass measurements at processing. [Download it from the Penn State Data Commons](https://doi.org/10.26208/mgqv-9y15)

**Bovine respiratory disease dataset.** Activity, milk feeding, grain feeding, body weight, health exam and ultrasound records for predicting bovine respiratory disease in calves. [GitHub repository](https://github.com/HenReeco/BRD)

## Annotation pipeline

Outlining animals by hand is the slowest part of building a vision model. In our pipeline, a general-purpose segmentation model proposes an outline for each animal, a person accepts or corrects it in CalfNet, and the corrected outlines train a small model built for that one job. Presented at DCOSS-IoT 2026. [Read the paper](https://doi.org/10.1109/dcoss-iot69657.2026.00093), or see the [project page](../faster-image-labelling/) for the results.

