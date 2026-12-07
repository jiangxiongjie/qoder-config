---
name: excel-image-handling-preference
description: User preferences for handling multiple images in Excel processing tasks
metadata:
  type: feedback
---

When processing Excel files with image URLs, insert ALL images from each row into adjacent columns (L, M, N...), not just the first one.

**Why:** User needs to see all images associated with each record, not a subset. Initial approach of only inserting the first image was incomplete.

**How to apply:** When an Excel cell contains comma-separated image URLs, download all of them and place each in a separate adjacent column starting from the target column. Add headers like "图片2", "图片3" for extra columns. Support up to 6 images per row.

---

Use original pixel dimensions for inserted images (with max 800px cap for very large images), not compressed thumbnails. Dynamically adjust Excel row height and column width based on actual image dimensions.

**Why:** Compressed/thumbnail images (120x80px) were too small and unclear. User needs to see image details clearly.

**How to apply:** Skip image resizing unless dimensions exceed 800px. Calculate Excel row height as `image_height * 0.75 + 10` and column width as `image_width * 0.15 + 5` to match actual pixel size.
