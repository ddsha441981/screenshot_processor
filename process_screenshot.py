import sys
import os
import asyncio
from extract_code import extract_code_text
from CaptureResponseAPI import run_llm_query

async def main(img_path):
    try:
        code_data = extract_code_text(img_path)

        if code_data['raw_text'].strip():
            print("[LLM] Querying LLM API...")
            result = await run_llm_query(code_data['raw_text'])
            print("[LLM] Response received.")
            # show_message(result)  # uncomment if needed
            # print(result)
            print("[LLM] Response received.")
            print(result, flush=True)  # <--- Important! flush=True forces immediate output to C++

        else:
            print("[ProcessScreenshot] No code-related content found. Skipping.")

    except Exception as e:
        print(f"[ProcessScreenshot Error] Exception while processing: {e}")

    finally:
        try:
            if os.path.exists(img_path):
                os.remove(img_path)
                print(f"[ProcessScreenshot] Deleted screenshot: {img_path}")
            else:
                print(f"[ProcessScreenshot] Screenshot already deleted or not found: {img_path}")
        except Exception as e:
            print(f"[ProcessScreenshot Error] Could not delete screenshot: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("[ProcessScreenshot Error] Usage: python process_screenshot.py <image_path>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1]))

