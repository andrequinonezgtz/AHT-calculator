from fastapi import UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi import FastAPI
import pytesseract as tess
from PIL import Image
import re

app = FastAPI()
@app.get("/")
def home():
    return HTMLResponse("""
    <!DOCTYPE html>
<html>
<head>
    <title>AHT OCR Tool</title>
</head>
<body>

    <h2>Upload Call Log Image</h2>

    <input type="file" id="imageInput" />
    <button onclick="uploadImage()">Calculate AHT</button>

    <h3 id="result"></h3>

<script>

async function uploadImage() {
    const fileInput = document.getElementById("imageInput");
    const file = fileInput.files[0];

    if (!file) {
        alert("Please select an image first.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch("/upload", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    document.getElementById("result").innerText =
        "Average Handle Time: " + data.average_minutes + " minutes";
}

</script>

</body>
</html>
    """)
@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    log_IMG = Image.open(file.file)
    log_TEXT = tess.image_to_string(log_IMG)

    durations_extraction = re.findall(r"\d{2}:\d{2}:\d{2} \.\.\.", log_TEXT) + re.findall(r"\d{2}:\d{2} min", log_TEXT) + re.findall(r"\d{2}:\d{2} sec",log_TEXT)

    splitty = []
    total_seconds = []

    for i in range(len(durations_extraction)):
        splitty.append(re.split(r"[:\s]",durations_extraction[i]))
    for i in range(len(splitty)):
        if len(splitty[i]) == 4:
            total_seconds.append(int(splitty[i][0])*3600 + int(splitty[i][1])*60 + int(splitty[i][2]))
        elif len(splitty[i]) == 3:
            if splitty[i][2] == "min":
                total_seconds.append(int(splitty[i][0]) * 60 + int(splitty[i][1]))
            elif splitty[i][2] == "sec":
                total_seconds.append(int(splitty[i][1]))

    if not total_seconds:
        return {"average_minutes": 0}
    
    sum_total= sum(total_seconds)
    avg_AHT = sum_total / len(total_seconds)
    convert_min = avg_AHT / 60

    return {
    "average_minutes": round(convert_min)
    }

