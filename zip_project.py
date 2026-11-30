import os, zipfile, sys

def zip_dir(source_dir, output_path):
    # Ensure parent directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(source_dir):
            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, source_dir)
                zf.write(abs_path, rel_path)
    print(f"Created zip: {output_path}")

if __name__ == "__main__":
    src = os.path.abspath(os.path.dirname(__file__))
    out = os.path.join(src, "zane_ai_full_package.zip")
    zip_dir(src, out)
