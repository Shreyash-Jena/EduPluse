import os
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from config import REPORT_DIR

def generate_report_pdf(event_log):
    os.makedirs(REPORT_DIR, exist_ok=True)
    pdf_path = os.path.join(REPORT_DIR, "session_report.pdf")
    c = canvas.Canvas(pdf_path, pagesize=letter)

    total_len = len(event_log["timestamps"])

    # Dynamic calculation of average attention score
    scores = event_log.get("attention_score", [])
    if scores and len(scores) > 0:
        avg_score = sum(scores) / len(scores)
        attention_msg = f"Final Weighted Attention Score: {avg_score:.3f} / 1.000"
    else:
        avg_score = 0.0
        attention_msg = "No attention score data available."

    # Document Header & Summary Metrics
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, 750, "EduPulse Session Report (ver2)")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 720, attention_msg)

    c.setFont("Helvetica", 10)
    c.drawString(50, 695, f"Total Sampled Frames: {total_len}")
    
    if total_len > 0:
        drowsy_pct = (sum(event_log.get("drowsiness", [])) / total_len) * 100
        distract_pct = (sum(event_log.get("distraction", [])) / total_len) * 100
        talking_pct = (sum(event_log.get("talking", [])) / total_len) * 100
        no_face_pct = (sum(event_log.get("no_face", [])) / total_len) * 100
        multi_face_pct = (sum(event_log.get("multiple_faces", [])) / total_len) * 100

        c.drawString(50, 675, f"• Drowsiness Percentage: {drowsy_pct:.1f}%")
        c.drawString(50, 660, f"• Distraction Percentage: {distract_pct:.1f}%")
        c.drawString(50, 645, f"• Talking Percentage: {talking_pct:.1f}%")
        c.drawString(50, 630, f"• No Face Detected: {no_face_pct:.1f}%")
        c.drawString(50, 615, f"• Multiple Faces Detected: {multi_face_pct:.1f}%")

    c.showPage()

    for event in ["drowsiness", "talking", "distraction", "no_face", "multiple_faces", "attention_score"]:
        timestamps = event_log.get("timestamps", [])
        values = event_log.get(event, [])

        # Pad short lists with 0s to match timestamp length
        if len(values) < total_len:
            values += [0] * (total_len - len(values))

        if not timestamps or not values:
            continue

        # Plot the graph
        plt.figure(figsize=(6, 3))
        plt.plot(timestamps, values, marker='o', label=event.replace("_", " ").capitalize())
        plt.title(f"{event.replace('_', ' ').capitalize()} Over Time")
        plt.xlabel("Timestamp")
        plt.ylabel("Score / Detection")
        plt.grid(True)

        image_path = os.path.join(REPORT_DIR, f"{event}.png")
        plt.tight_layout()
        plt.savefig(image_path)
        plt.close()

        # Add graph to PDF
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, 750, f"{event.replace('_', ' ').capitalize()} Telemetry Graph")
        c.drawImage(ImageReader(image_path), 50, 450, width=500, height=250)
        c.showPage()

    c.save()
    print(f"✅ PDF report saved at: {pdf_path}")
