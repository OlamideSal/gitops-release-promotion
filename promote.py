"""Prepare an immutable release change; never talks to a registry or cluster."""
import argparse
import json
import re
from pathlib import Path

IMAGE = re.compile(r"[a-z0-9][a-z0-9._:/-]*@sha256:[a-f0-9]{64}")

def validate_image(image):
    if not IMAGE.fullmatch(image):
        raise ValueError("Use a repository-qualified sha256 image digest, not a tag")
    repository, digest = image.rsplit("@sha256:", 1)
    if "/" not in repository or repository.startswith("example.invalid/") or digest == "0"*64:
        raise ValueError("Replace the placeholder with a verified registry digest")
    if ":" in repository.rsplit("/", 1)[-1]:
        raise ValueError("Do not include a mutable tag")
    return image

def promote(manifest, image, container="web"):
    validate_image(image)
    containers = manifest["spec"]["template"]["spec"]["containers"]
    targets = [c for c in containers if c["name"] == container]
    if len(targets) != 1:
        raise ValueError("Expected exactly one matching container")
    # Copy rather than mutate caller state.
    result = json.loads(json.dumps(manifest))
    for c in result["spec"]["template"]["spec"]["containers"]:
        if c["name"] == container:
            c["image"] = image
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True)
    parser.add_argument("--manifest", type=Path, default=Path("deployment.json"))
    parser.add_argument("--container", default="web")
    parser.add_argument("--write", action="store_true", help="Write desired state instead of previewing")
    args = parser.parse_args()
    try:
        result = promote(json.loads(args.manifest.read_text()), args.image, args.container)
        output = json.dumps(result, indent=2) + "\n"
        if args.write:
            args.manifest.write_text(output)
        else:
            print(output, end="")
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Release validation failed: {exc}\n")

if __name__ == "__main__":
    main()
