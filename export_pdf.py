import os
import win32com.client

ppt_path = os.path.abspath("Rajasthan_Police_Hackathon_2026_Smart_Phishing_Detection.pptx")
pdf_path = os.path.abspath("Rajasthan_Police_Hackathon_2026_Smart_Phishing_Detection.pdf")

print(f"[*] Opening PowerPoint to export PDF...")
print(f"    Source: {ppt_path}")
print(f"    Target: {pdf_path}")

powerpoint = win32com.client.Dispatch("PowerPoint.Application")
try:
    deck = powerpoint.Presentations.Open(ppt_path, WithWindow=False)
    deck.SaveAs(pdf_path, 32) # 32 is ppSaveAsPDF
    deck.Close()
    print(f"[+] Successfully exported PDF! Size: {os.path.getsize(pdf_path)} bytes")
except Exception as e:
    print(f"[!] Export error: {e}")
finally:
    powerpoint.Quit()
