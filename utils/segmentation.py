import cv2
import numpy as np
import os

def count_cells_watershed(image_path, output_folder='static/output'):
    """
    Counts cells in an image using the Watershed algorithm.
    
    Args:
        image_path (str): Path to the input image.
        output_folder (str): Folder to save the segmented result.
        
    Returns:
        int: The number of cells estimated.
        str: The filename of the saved segmented image (relative to output_folder).
    """
    # 1. Load image
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not load image from {image_path}")
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 2. Preprocessing
    # Otsu's thresholding
    ret, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Noise removal (Morphological Opening)
    kernel = np.ones((3,3), np.uint8)
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)

    # 3. Sure background area (Dilation)
    sure_bg = cv2.dilate(opening, kernel, iterations=3)

    # 4. Sure foreground area (Distance Transform)
    dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    # Thresholding the distance transform to get sure foreground
    # 0.7 * max_dist is a tunable parameter. 
    ret, sure_fg = cv2.threshold(dist_transform, 0.5 * dist_transform.max(), 255, 0)

    # 5. Unknown region
    sure_fg = np.uint8(sure_fg)
    unknown = cv2.subtract(sure_bg, sure_fg)

    # 6. Marker labelling
    ret, markers = cv2.connectedComponents(sure_fg)
    # Add one to all labels so that sure background is not 0, but 1
    markers = markers + 1
    # Now, mark the region of unknown with zero
    markers[unknown == 255] = 0

    # 7. Apply Watershed
    markers = cv2.watershed(img, markers)
    
    # 8. Post-processing Visualization
    # Mark boundaries in Red
    img[markers == -1] = [0, 0, 255] 
    
    # Count cells (unique markers minus the background '1' and boundaries '-1')
    unique_markers = np.unique(markers)
    # Filter out -1 (boundary) and 1 (background)
    valid_cells = [m for m in unique_markers if m > 1]
    cell_count = len(valid_cells)

    # Save the result
    filename = os.path.basename(image_path)
    name, ext = os.path.splitext(filename)
    output_filename = f"segmented_{name}{ext}"
    output_path = os.path.join(output_folder, output_filename)
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    cv2.imwrite(output_path, img)
    
    return cell_count, output_filename
