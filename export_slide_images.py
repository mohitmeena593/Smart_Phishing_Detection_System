import os
import win32com.client

ppt_path = os.path.abspath("Rajasthan_Police_Hackathon_2026_Smart_Phishing_Detection.pptx")
out_dir = os.path.abspath("presentation_preview")
os.makedirs(out_dir, exist_ok=True)

print(f"[*] Exporting slides to PNGs in: {out_dir}")
powerpoint = win32com.client.Dispatch("PowerPoint.Application")
try:
    deck = powerpoint.Presentations.Open(ppt_path, WithWindow=False)
    for i, slide in enumerate(deck.Slides, 1):
        slide_img = os.path.join(out_dir, f"slide_{i}.png")
        slide.Export(slide_img, "PNG", 1920, 1080)
        print(f"    Exported Slide {i} -> {slide_img}")
    deck.Close()
    print("[+] All slides exported to PNG successfully!")
finally:
    powerpoint.Quit()
