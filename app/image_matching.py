import cv2
import numpy as np



def compare_images(image_path_1, image_path_2):
    """
    Compare two images using ORB, Lowe's Ratio Test,
    and RANSAC geometric verification.

    Returns:
        Similarity percentage, or None if comparison
        could not be performed.
    """

    try:
        # Load images
        image1 = cv2.imread(image_path_1)
        image2 = cv2.imread(image_path_2)

        if image1 is None or image2 is None:
            return None

        # Convert to grayscale
        gray1 = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)

        # Detect ORB features
        orb = cv2.ORB_create(nfeatures=1500)

        keypoints1, descriptors1 = orb.detectAndCompute(gray1, None)
        keypoints2, descriptors2 = orb.detectAndCompute(gray2, None)

        if descriptors1 is None or descriptors2 is None:
            return None

        # Match features
        matcher = cv2.BFMatcher(cv2.NORM_HAMMING)

        matches = matcher.knnMatch(
            descriptors1,
            descriptors2,
            k=2
        )

        # Keep reliable matches
        good_matches = []

        for pair in matches:
            if len(pair) == 2:
                first, second = pair

                if first.distance < 0.75 * second.distance:
                    good_matches.append(first)

        if len(good_matches) < 8:
            return 0

        # Get matching feature coordinates
        points1 = np.float32([
            keypoints1[m.queryIdx].pt for m in good_matches
        ]).reshape(-1, 1, 2)

        points2 = np.float32([
            keypoints2[m.trainIdx].pt for m in good_matches
        ]).reshape(-1, 1, 2)

        # Verify matches using RANSAC
        homography, mask = cv2.findHomography(
            points1,
            points2,
            cv2.RANSAC,
            5.0
        )

        if homography is None or mask is None:
            return 0

        inliers = int(mask.sum())

        if inliers < 5:
            return 0

        similarity = (inliers / len(good_matches)) * 100

        return round(similarity, 2)

    except (cv2.error, TypeError, ValueError, OSError):
        return None

