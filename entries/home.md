---
# The home page media. "hero" is the large panel under the headline. Several clips, written as
#   file | what it shows; file | what it shows
# play one after another, with dots to move between them.

hero: home/detect.mp4 | Drone view of young turkeys, each boxed and labelled with what it is doing; home/foot-vs-drone.mp4 | Side by side: a worker walking through a commercial turkey barn, and a small drone hovering over the flock in the same barn; home/calf-scan.mp4 | Side by side: a 3D scan of a calf in its pen, and the calf isolated from the scan; home/turkey-scan.mp4 | Side by side: a 3D scan of turkeys, and a single bird as a 3D shape; home/weights.mp4 | Overhead view of turkeys, each outlined and labelled with an estimated weight
---
# Each line starting with ## begins a new row that scrolls sideways.
# Under it, one line per card:
#   ![What it shows](folder/file.mp4 "Label | Headline")     a large card with text
#   ![What it shows](folder/file.mp4 "Label | Headline | light")   the same on white, for drawings
#   ![What it shows](folder/file.mp4)                         a small square, no text
# Videos play silently in a loop. The text in [ ] is read out to people who cannot see the picture.
# The cards in the first row cover published work only. The fuller version is internal/entries/home.md.

## Get to know the work

![Turkey poults crowding around and pecking at the camera](drone/poults.mp4 "In the barn | It starts with the animals.")
![Overhead depth image of turkeys, some highlighted in green](toms/segmentation.webp "Weight | A camera that estimates every bird's weight.")
![Drone video of young turkeys, each boxed and labelled by behavior](drone/behavior.mp4 "Behavior | A drone that sees what each bird is doing.")
![Thermal camera image of a cow](thermal/thermal-a.webp "Temperature | Seeing body heat from a distance.")
![A white turkey walking in a research pen](general/turkey-in-pen.webp "Open data | Two datasets anyone can download.")
![Tissue slide coloured by the model](tools/histology-prediction.webp "Tissue | Reading microscope slides automatically.")

## More from the lab

![Depth map of turkey hens seen from above](hens/depth.webp)
![3D scan of a cow in a handling chute](lidar/chute.mp4)
![One turkey highlighted in green by the model](wall/mask.webp)
![Overhead image of turkey hens marked with boxes](hens/boxes.webp)
![A calf seen from above in a 3D scan](lidar/calf-top-view.webp)
![Lines across a hen's body marking its widths](hens/keypoints-outline.webp)
![A small drone resting on an open hand](drone/drone-hand.webp)
![A white turkey walking in a research pen](general/turkey-in-pen.webp)
![Screen recording of a tool for outlining calves in images](tools/calfnet.mp4)
![A tissue slide split down the middle: stained on the left, coloured by the model on the right](tools/histology-split.webp)
![Four overhead camera views of chickens in pens](broilers/four-cameras.webp)
![Top view of an animal with its measurements](pointcloud/top-view.webp)
