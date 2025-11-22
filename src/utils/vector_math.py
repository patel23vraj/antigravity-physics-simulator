"""3D vector operations and utilities."""

import numpy as np
from typing import Union, Tuple

def magnitude(vector: np.ndarray) -> float:
    """Calculate magnitude of a vector."""
    return np.linalg.norm(vector)

def normalize(vector: np.ndarray) -> np.ndarray:
    """Normalize vector to unit length."""
    mag = magnitude(vector)
    if mag == 0:
        return np.zeros_like(vector)
    return vector / mag

def distance(pos1: np.ndarray, pos2: np.ndarray) -> float:
    """Calculate distance between two positions."""
    return magnitude(pos2 - pos1)

def unit_vector(pos1: np.ndarray, pos2: np.ndarray) -> np.ndarray:
    """Unit vector from pos1 to pos2."""
    return normalize(pos2 - pos1)

def cross_product(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cross product of two 3D vectors."""
    return np.cross(a, b)

def dot_product(a: np.ndarray, b: np.ndarray) -> float:
    """Dot product of two vectors."""
    return np.dot(a, b)

def angle_between(a: np.ndarray, b: np.ndarray) -> float:
    """Angle between two vectors in radians."""
    cos_angle = dot_product(normalize(a), normalize(b))
    return np.arccos(np.clip(cos_angle, -1.0, 1.0))

def rotate_vector(vector: np.ndarray, axis: np.ndarray, angle: float) -> np.ndarray:
    """Rotate vector around axis by angle (Rodrigues' formula)."""
    axis = normalize(axis)
    cos_angle = np.cos(angle)
    sin_angle = np.sin(angle)
    
    return (vector * cos_angle + 
            cross_product(axis, vector) * sin_angle + 
            axis * dot_product(axis, vector) * (1 - cos_angle))

def spherical_to_cartesian(r: float, theta: float, phi: float) -> np.ndarray:
    """Convert spherical coordinates to Cartesian."""
    x = r * np.sin(theta) * np.cos(phi)
    y = r * np.sin(theta) * np.sin(phi)
    z = r * np.cos(theta)
    return np.array([x, y, z])

def cartesian_to_spherical(pos: np.ndarray) -> Tuple[float, float, float]:
    """Convert Cartesian coordinates to spherical."""
    r = magnitude(pos)
    if r == 0:
        return 0.0, 0.0, 0.0
    
    theta = np.arccos(pos[2] / r)
    phi = np.arctan2(pos[1], pos[0])
    return r, theta, phi