# Estimating Detection Distance for NanoOWL

This document estimates the maximum distance at which the **NanoOWL** model (with 768×768 input resolution) can detect objects using a 5 MP camera with a 160° field of view (FOV).

## 1. Input Setup

### Camera Specs

- **Resolution:** 5 MP (≈ 2592×1944 px)
- **FOV (Diagonal):** 160°

### NanoOWL Model

- **Input Resolution:** 768×768 px
- **Minimum Object Width for Detection:** \~30 px (based on general object detection literature)

## 2. Pixel Density Calculation

We calculate how many pixels correspond to one degree of visual angle:

```text
Pixels per degree ≈ 768 px / 160° = 4.8 px/°
```

Each pixel spans:

```text
1 px ≈ 1 / 4.8 = 0.208°
```

## 3. Angular Width Requirement

To detect an object, it must span at least 30 px:

```text
Angular size (θ) = 30 px × 0.208° = 6.25°
```

Convert degrees to radians for trigonometric distance calculation:

```text
θ_rad = 6.25 × π / 180 ≈ 0.109 radians
```

## 4. Distance Estimation Formula

Using the small angle approximation:

```text
distance ≈ object_real_width / θ_rad
```

## 5. Distance Estimates

### For a 10 cm wide object:

```text
distance ≈ 10 cm / 0.109 ≈ 91.74 cm ≈ 0.9 m
```

### For a 20 cm wide object (e.g., human face):

```text
distance ≈ 20 cm / 0.109 ≈ 183.5 cm ≈ 1.8 m
```

### For a 50 cm wide object (e.g., human torso):

```text
distance ≈ 50 cm / 0.109 ≈ 458.7 cm ≈ 4.6 m
```

## 6. Summary Table

| Object Size (cm) | Angular Width (°) | Detection Distance (m) |
| ---------------- | ----------------- | ---------------------- |
| 10               | 6.25              | \~0.9                  |
| 20               | 6.25              | \~1.8                  |
| 50               | 6.25              | \~4.6                  |

> These estimates assume ideal conditions: good lighting, clear view, frontal orientation, and minimal occlusion.


## 7. Real-World Factors to Consider

- **Larger Minimum Size:** If the model needs 40 px instead of 30 px, angular size increases to 8.33°, reducing detection distance.
- **Lens Distortion:** A 160° FOV camera has peripheral distortion affecting accuracy.
- **Object Pose:** Side-facing or occluded objects may reduce detection capability.
- **Lighting Conditions:** Low-light may increase minimum detectable size.


## 8. References

1. [NanoOWL GitHub](https://github.com/NVIDIA-AI-IOT/nanoowl)
2. [YOLO Detection Performance vs Resolution (arXiv)](https://arxiv.org/abs/2209.08237)

