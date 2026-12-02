---
title: Automated histological phenotyping of mammary tissue in dairy heifers
summary: Semantic segmentation models quantify ductal and adipose tissue in mammary biopsy images from Holstein heifers, as an alternative to manual morphometry.
theme: tissue
status: published
order: 3
image: tools/histology-raw.webp
image_alt: Pink and purple stained tissue sections on a microscope slide
result: Tissue areas were within 5% of manual measurement for most tissues and ages.
result_source: Casella and colleagues, Journal of Dairy Science, 2026. 130 slides from Holstein heifers.
---
Mammary development in prepubertal heifers is associated with future milk production, but manual morphometric analysis of histological slides is time-consuming.

Biopsies were collected from Holstein heifers at 10, 26, 39 and 52 weeks of age. A set of 130 slide images was labelled by hand and used to train segmentation models that mark each pixel as duct, fat or other tissue. This work was done during Enrico Casella's postdoc at the University of Wisconsin-Madison.

![Stained tissue on a microscope slide](tools/histology-raw.webp "Mammary gland tissue slide.")
![The same tissue coloured by hand-drawn labels](tools/histology-labels.webp "Hand labels: whole tissue, ducts and fat.")
![The same tissue coloured by the model](tools/histology-prediction.webp "The model's prediction.")
