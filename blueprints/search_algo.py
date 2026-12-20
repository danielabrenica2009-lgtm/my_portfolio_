import math
from flask import Blueprint, jsonify, render_template, request

search_algo_bp = Blueprint("search_algo", __name__, url_prefix="/search")

DEFAULT_ARRAY = [4, 11, 17, 23, 31, 38, 45, 52, 60, 68, 75, 84, 91, 99]


def _parse_array(raw_values):
    """Parse comma-separated integers or fall back to the default array."""
    if not raw_values:
        return list(DEFAULT_ARRAY)
    items = []
    for part in str(raw_values).split(","):
        token = part.strip()
        if token != "":
            items.append(int(token))
    return items if items else list(DEFAULT_ARRAY)


def linear_search(arr, target):
    """Perform Linear Search and return step-by-step trace metadata."""
    steps = []
    found_index = -1
    for i, val in enumerate(arr):
        matched = val == target
        steps.append({
            "step": len(steps) + 1,
            "index": i,
            "value": val,
            "matched": matched,
            "note": f"Compare index {i} ({val}) with target {target}",
        })
        if matched:
            found_index = i
            break
    return {
        "algorithm": "linear",
        "title": "Linear Search",
        "time_complexity": "O(n)",
        "space_complexity": "O(1)",
        "requires_sorted": False,
        "target": target,
        "found": found_index != -1,
        "index": found_index,
        "comparisons": len(steps),
        "steps": steps,
    }


def binary_search(arr, target):
    """Perform Binary Search on a sorted array with step-by-step trace."""
    sorted_arr = sorted(arr)
    steps = []
    low, high = 0, len(sorted_arr) - 1
    found_index = -1

    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_arr[mid]
        matched = mid_val == target
        steps.append({
            "step": len(steps) + 1,
            "low": low,
            "mid": mid,
            "high": high,
            "value": mid_val,
            "matched": matched,
            "note": f"low={low}, high={high}, mid={mid} ({mid_val})",
        })
        if matched:
            found_index = mid
            break
        if mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return {
        "algorithm": "binary",
        "title": "Binary Search",
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)",
        "requires_sorted": True,
        "array": sorted_arr,
        "target": target,
        "found": found_index != -1,
        "index": found_index,
        "comparisons": len(steps),
        "steps": steps,
    }


def jump_search(arr, target):
    """Perform Jump Search on a sorted array with block jump and linear fallback steps."""
    sorted_arr = sorted(arr)
    n = len(sorted_arr)
    steps = []
    found_index = -1

    if n == 0:
        return {
            "algorithm": "jump",
            "title": "Jump Search",
            "time_complexity": "O(sqrt(n))",
            "space_complexity": "O(1)",
            "requires_sorted": True,
            "array": sorted_arr,
            "target": target,
            "found": False,
            "index": -1,
            "comparisons": 0,
            "steps": steps,
        }

    step_size = max(1, int(math.isqrt(n)))
    prev = 0
    curr = 0

    while curr < n and sorted_arr[curr] < target:
        steps.append({
            "phase": "jump",
            "index": curr,
            "value": sorted_arr[curr],
            "block_size": step_size,
            "note": f"Jump to index {curr} ({sorted_arr[curr]}) < {target}",
        })
        prev = curr
        curr += step_size

    if curr < n:
        steps.append({
            "phase": "jump_stop",
            "index": curr,
            "value": sorted_arr[curr],
            "block_size": step_size,
            "note": f"Stop jump at index {curr} ({sorted_arr[curr]}) >= {target}",
        })

    upper = min(curr, n - 1)
    idx = prev
    while idx <= upper:
        matched = sorted_arr[idx] == target
        steps.append({
            "phase": "linear_block",
            "index": idx,
            "value": sorted_arr[idx],
            "matched": matched,
            "note": f"Scan block index {idx} ({sorted_arr[idx]})",
        })
        if matched:
            found_index = idx
            break
        if sorted_arr[idx] > target:
            break
        idx += 1

    return {
        "algorithm": "jump",
        "title": "Jump Search",
        "time_complexity": "O(sqrt(n))",
        "space_complexity": "O(1)",
        "requires_sorted": True,
        "array": sorted_arr,
        "target": target,
        "found": found_index != -1,
        "index": found_index,
        "comparisons": len(steps),
        "steps": steps,
    }


def exponential_search(arr, target):
    """Perform Exponential Search using range doubling followed by Binary Search."""
    sorted_arr = sorted(arr)
    n = len(sorted_arr)
    steps = []
    found_index = -1

    if n == 0:
        return {
            "algorithm": "exponential",
            "title": "Exponential Search",
            "time_complexity": "O(log n)",
            "space_complexity": "O(1)",
            "requires_sorted": True,
            "array": sorted_arr,
            "target": target,
            "found": False,
            "index": -1,
            "comparisons": 0,
            "steps": steps,
        }

    steps.append({
        "phase": "bound",
        "index": 0,
        "value": sorted_arr[0],
        "matched": sorted_arr[0] == target,
        "note": f"Check index 0 ({sorted_arr[0]})",
    })

    if sorted_arr[0] == target:
        found_index = 0
    else:
        bound = 1
        while bound < n and sorted_arr[bound] <= target:
            steps.append({
                "phase": "bound",
                "index": bound,
                "value": sorted_arr[bound],
                "matched": sorted_arr[bound] == target,
                "note": f"Bound at {bound} ({sorted_arr[bound]}) <= {target}",
            })
            bound *= 2

        low = bound // 2
        high = min(bound, n - 1)
        while low <= high:
            mid = (low + high) // 2
            mid_val = sorted_arr[mid]
            matched = mid_val == target
            steps.append({
                "phase": "binary",
                "low": low,
                "mid": mid,
                "high": high,
                "value": mid_val,
                "matched": matched,
                "note": f"Binary range [{low}, {high}], mid={mid} ({mid_val})",
            })
            if matched:
                found_index = mid
                break
            if mid_val < target:
                low = mid + 1
            else:
                high = mid - 1

    return {
        "algorithm": "exponential",
        "title": "Exponential Search",
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)",
        "requires_sorted": True,
        "array": sorted_arr,
        "target": target,
        "found": found_index != -1,
        "index": found_index,
        "comparisons": len(steps),
        "steps": steps,
    }


def hash_table_search(arr, target, table_size=11):
    """Build a separate-chaining Hash Table and search for target."""
    size = max(5, int(table_size))
    buckets = [[] for _ in range(size)]
    for val in arr:
        slot = val % size
        buckets[slot].append(val)

    target_slot = target % size
    bucket = buckets[target_slot]
    steps = []
    found = False

    for pos, val in enumerate(bucket):
        matched = val == target
        steps.append({
            "slot": target_slot,
            "bucket_index": pos,
            "value": val,
            "matched": matched,
            "note": f"Bucket {target_slot}[{pos}] = {val}",
        })
        if matched:
            found = True
            break

    return {
        "algorithm": "hash",
        "title": "Hash Table Search",
        "time_complexity": "O(1) avg / O(n) worst",
        "space_complexity": "O(n)",
        "requires_sorted": False,
        "table_size": size,
        "buckets": buckets,
        "target": target,
        "target_slot": target_slot,
        "found": found,
        "index": target_slot if found else -1,
        "comparisons": len(steps),
        "steps": steps,
    }


ALGO_MAP = {
    "linear": linear_search,
    "binary": binary_search,
    "jump": jump_search,
    "exponential": exponential_search,
    "hash": hash_table_search,
}


@search_algo_bp.route("/linear")
def linear_view():
    """Render Linear Search visualizer page."""
    return render_template("search_linear.html", default_array=DEFAULT_ARRAY)


@search_algo_bp.route("/binary")
def binary_view():
    """Render Binary Search visualizer page."""
    return render_template("search_binary.html", default_array=sorted(DEFAULT_ARRAY))


@search_algo_bp.route("/jump")
def jump_view():
    """Render Jump Search visualizer page."""
    return render_template("search_jump.html", default_array=sorted(DEFAULT_ARRAY))


@search_algo_bp.route("/exponential")
def exponential_view():
    """Render Exponential Search visualizer page."""
    return render_template("search_exponential.html", default_array=sorted(DEFAULT_ARRAY))


@search_algo_bp.route("/hash")
def hash_view():
    """Render Hash Table Search visualizer page."""
    return render_template("search_hash.html", default_array=DEFAULT_ARRAY)


@search_algo_bp.route("/api/<algo>", methods=["POST"])
def run_search_api(algo):
    """Execute a search algorithm from JSON payload and return trace data."""
    handler = ALGO_MAP.get(algo)
    if not handler:
        return jsonify({"error": "Unknown search algorithm."}), 404

    payload = request.get_json(silent=True) or {}
    try:
        arr = _parse_array(payload.get("array", ""))
        target = int(payload.get("target", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Array must contain comma-separated integers and target must be an integer."}), 400

    if algo == "hash":
        table_size = payload.get("table_size", 11)
        result = handler(arr, target, table_size=table_size)
    else:
        result = handler(arr, target)

    return jsonify(result)