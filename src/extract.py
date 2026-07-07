"""
Step 1: Extraction
-------------------
Pulls raw text (page by page) and embedded images (saved to disk) from any
inspection-style PDF (inspection report OR thermal report).

Usage:
    python extract.py input/Main_DDR.pdf output/extracted_main
"""

import sys
import os
import json
import fitz  # PyMuPDF


def extract_pdf(pdf_path: str, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    images_dir = os.path.join(out_dir, "images")
    os.makedirs(images_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    pages_data = []

    for page_index in range(len(doc)):
        page = doc[page_index]
        text = page.get_text("text").strip()

        image_list = page.get_images(full=True)
        saved_images = []
        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            ext = base_image["ext"]
            fname = f"page{page_index + 1}_img{img_index + 1}.{ext}"
            fpath = os.path.join(images_dir, fname)
            with open(fpath, "wb") as f:
                f.write(image_bytes)
            saved_images.append(fpath)

        pages_data.append({
            "page_number": page_index + 1,
            "text": text,
            "images": saved_images
        })

    doc.close()

    result = {
        "source_file": pdf_path,
        "num_pages": len(pages_data),
        "pages": pages_data
    }

    out_json = os.path.join(out_dir, "extracted.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"[OK] Extracted {len(pages_data)} pages from {pdf_path}")
    print(f"[OK] Images saved to {images_dir}")
    print(f"[OK] Structured data saved to {out_json}")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python extract.py <pdf_path> <output_dir>")
        sys.exit(1)

    extract_pdf(sys.argv[1], sys.argv[2])
