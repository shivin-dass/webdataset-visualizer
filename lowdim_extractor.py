"""
Utilities for extracting action and proprioception data from lowdim.npz files.

The lowdim.npz file contains:
- Action commands: robot__action__*
- Actual robot state: robot__actual__*
- Desired robot state: robot__desired__*
- Camera extrinsics and intrinsics
"""

import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


def extract_lowdim_info(sample: dict[str, Any]) -> dict[str, Any]:
    """
    Extract action and proprioception information from lowdim.npz in a sample.

    Args:
        sample: WebDataset sample dictionary

    Returns:
        Dictionary with structured lowdim data:
        {
            "has_lowdim": bool,
            "actions": dict,          # Action commands
            "proprioception": dict,   # Actual robot state
            "desired_state": dict,    # Desired robot state
            "camera_info": dict,      # Camera extrinsics/intrinsics
            "metadata": dict,         # Timestep info, masks, etc.
        }
    """
    result = {
        "has_lowdim": False,
        "actions": {},
        "proprioception": {},
        "desired_state": {},
        "camera_info": {},
        "metadata": {},
    }

    # Check if lowdim.npz exists
    if "lowdim.npz" not in sample:
        return result

    lowdim_data = sample["lowdim.npz"]
    if not isinstance(lowdim_data, dict):
        logger.warning(f"lowdim.npz is not a dict, got {type(lowdim_data)}")
        return result

    result["has_lowdim"] = True

    # Categorize keys
    for key, value in lowdim_data.items():
        if key.startswith("robot__action__"):
            # Action commands (what the policy wants to do)
            result["actions"][key] = value
        elif key.startswith("robot__actual__"):
            # Proprioception (actual robot state)
            result["proprioception"][key] = value
        elif key.startswith("robot__desired__"):
            # Desired state (from lower-level controller)
            result["desired_state"][key] = value
        elif key.startswith("extrinsics.") or key.startswith("original_intrinsics.") or key.startswith(
            "rescaled_intrinsics."
        ):
            # Camera calibration data
            result["camera_info"][key] = value
        else:
            # Other metadata (masks, etc.)
            result["metadata"][key] = value

    return result


def get_action_summary(actions: dict[str, np.ndarray]) -> dict[str, Any]:
    """
    Get a summary of action data.

    Args:
        actions: Dictionary of action arrays from extract_lowdim_info()

    Returns:
        Dictionary with:
        {
            "left_arm": {
                "xyz": array,
                "xyz_relative": array,
                "rotation": array,
                "gripper": array,
            },
            "right_arm": {...},
            "num_timesteps": int,
        }
    """
    summary = {"left_arm": {}, "right_arm": {}, "num_timesteps": 0}

    # Extract left arm actions
    for key, value in actions.items():
        if "__left::" in key:
            if "xyz" in key and "relative" not in key:
                summary["left_arm"]["xyz"] = value
            elif "xyz_relative" in key:
                summary["left_arm"]["xyz_relative"] = value
            elif "rot_6d" in key and "relative" not in key:
                summary["left_arm"]["rotation"] = value
            elif "grippers" in key:
                summary["left_arm"]["gripper"] = value

    # Extract right arm actions
    for key, value in actions.items():
        if "__right::" in key:
            if "xyz" in key and "relative" not in key:
                summary["right_arm"]["xyz"] = value
            elif "xyz_relative" in key:
                summary["right_arm"]["xyz_relative"] = value
            elif "rot_6d" in key and "relative" not in key:
                summary["right_arm"]["rotation"] = value
            elif "grippers" in key:
                summary["right_arm"]["gripper"] = value

    # Get number of timesteps from first action
    if actions:
        first_value = next(iter(actions.values()))
        summary["num_timesteps"] = len(first_value) if hasattr(first_value, "__len__") else 0

    return summary


def get_proprioception_summary(proprioception: dict[str, np.ndarray]) -> dict[str, Any]:
    """
    Get a summary of proprioception (actual robot state) data.

    Args:
        proprioception: Dictionary of proprioception arrays from extract_lowdim_info()

    Returns:
        Dictionary with:
        {
            "left_arm": {
                "xyz": array,
                "rotation": array,
                "gripper": array,
                "joint_positions": array,
                "joint_torques": array,
                "joint_velocities": array,
            },
            "right_arm": {...},
            "num_timesteps": int,
        }
    """
    summary = {"left_arm": {}, "right_arm": {}, "num_timesteps": 0}

    # Extract left arm proprioception
    for key, value in proprioception.items():
        if "__left::" in key:
            if "xyz" in key and "relative" not in key:
                summary["left_arm"]["xyz"] = value
            elif "rot_6d" in key and "relative" not in key:
                summary["left_arm"]["rotation"] = value
            elif "grippers" in key:
                summary["left_arm"]["gripper"] = value
            elif "joint_position" in key:
                summary["left_arm"]["joint_positions"] = value
            elif "joint_torque" in key and "external" not in key:
                summary["left_arm"]["joint_torques"] = value
            elif "joint_velocity" in key:
                summary["left_arm"]["joint_velocities"] = value
            elif "wrench" in key and "external" not in key:
                summary["left_arm"]["wrench"] = value

    # Extract right arm proprioception
    for key, value in proprioception.items():
        if "__right::" in key:
            if "xyz" in key and "relative" not in key:
                summary["right_arm"]["xyz"] = value
            elif "rot_6d" in key and "relative" not in key:
                summary["right_arm"]["rotation"] = value
            elif "grippers" in key:
                summary["right_arm"]["gripper"] = value
            elif "joint_position" in key:
                summary["right_arm"]["joint_positions"] = value
            elif "joint_torque" in key and "external" not in key:
                summary["right_arm"]["joint_torques"] = value
            elif "joint_velocity" in key:
                summary["right_arm"]["joint_velocities"] = value
            elif "wrench" in key and "external" not in key:
                summary["right_arm"]["wrench"] = value

    # Get number of timesteps from first proprioception value
    if proprioception:
        first_value = next(iter(proprioception.values()))
        summary["num_timesteps"] = len(first_value) if hasattr(first_value, "__len__") else 0

    return summary


def get_lowdim_stats(lowdim_info: dict[str, Any]) -> str:
    """
    Get human-readable statistics about lowdim data.

    Args:
        lowdim_info: Output from extract_lowdim_info()

    Returns:
        Formatted string with statistics
    """
    if not lowdim_info["has_lowdim"]:
        return "No lowdim.npz data found in sample"

    lines = []
    lines.append("**Lowdim Data Summary:**")
    lines.append("")

    # Action stats
    if lowdim_info["actions"]:
        action_summary = get_action_summary(lowdim_info["actions"])
        lines.append(f"- **Actions:** {len(lowdim_info['actions'])} keys, {action_summary['num_timesteps']} timesteps")

        if action_summary["left_arm"]:
            lines.append(f"  - Left arm: xyz, rotation, gripper")
        if action_summary["right_arm"]:
            lines.append(f"  - Right arm: xyz, rotation, gripper")

    # Proprioception stats
    if lowdim_info["proprioception"]:
        proprio_summary = get_proprioception_summary(lowdim_info["proprioception"])
        lines.append(
            f"- **Proprioception:** {len(lowdim_info['proprioception'])} keys, {proprio_summary['num_timesteps']} timesteps"
        )

        if proprio_summary["left_arm"]:
            lines.append(f"  - Left arm: pose, joints, torques, velocities")
        if proprio_summary["right_arm"]:
            lines.append(f"  - Right arm: pose, joints, torques, velocities")

    # Desired state stats
    if lowdim_info["desired_state"]:
        lines.append(f"- **Desired State:** {len(lowdim_info['desired_state'])} keys")

    # Camera info
    if lowdim_info["camera_info"]:
        num_extrinsics = sum(1 for k in lowdim_info["camera_info"] if k.startswith("extrinsics."))
        num_intrinsics = sum(1 for k in lowdim_info["camera_info"] if "intrinsics" in k)
        lines.append(f"- **Camera Info:** {num_extrinsics} extrinsics, {num_intrinsics} intrinsics")

    return "\n".join(lines)
