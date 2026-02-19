from flask import Flask, request, jsonify, render_template_string
import requests
import zipfile
import io
import os

app = Flask(__name__)

# Token Vercel lu yang tadi
VERCEL_TOKEN = "Vcp_21pQo5a4Vob4KI4fywYBrEKu9lF8Lis61XgVwN7lfs1Y4ejCTp14b1po"

# Tampilan HTML langsung di sini biar simpel
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Deployer Pro</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-black text-white min-h-screen flex items-center justify-center p-6">
    <div class="max-w-md w-full border border-slate-800 p-8 rounded-3xl bg-slate-900 shadow-2xl">
        <h1 class="text-3xl font-bold mb-6 text-center text-emerald-400">Deployer Single-File ⚡</h1>
        <input type="text" id="pname" placeholder="Nama Project" class="w-full mb-4 p-4 bg-black border border-slate-700 rounded-xl outline-none">
        <input type="file" id="fileInput" class="mb-6 block w-full text-sm text-slate-400">
        <button onclick="startDeploy()" id="btn" class="w-full bg-emerald-500 text-black font-bold py-4 rounded-xl hover:bg-emerald-400 transition">DEPLOY SEKARANG</button>
        <div id="status" class="mt-6 text-sm text-center"></div>
    </div>
    <script>
        async function startDeploy() {
            const file = document.getElementById('fileInput').files[0];
            const name = document.getElementById('pname').value;
            const status = document.getElementById('status');
            if(!file || !name) return alert("Isi semua dulu!");
            
            status.innerText = "Lagi deploy, sabar...";
            const fd = new FormData();
            fd.append('file', file);
            fd.append('project_name', name);

            const res = await fetch('/deploy', { method: 'POST', body: fd });
            const data = await res.json();
            if(data.url) status.innerHTML = `Sukses! <a href="https://${data.url}" class="text-emerald-400 underline" target="_blank text-wrap break-all">Cek Link</a>`;
            else status.innerText = "Gagal, cek log!";
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/deploy', methods=['POST'])
def deploy():
    zip_file = request.files.get('file')
    project_name = request.form.get('project_name')
    files_to_deploy = []
    
    with zipfile.ZipFile(io.BytesIO(zip_file.read())) as z:
        for info in z.infolist():
            if not info.is_dir():
                with z.open(info) as f:
                    files_to_deploy.append({
                        "file": info.filename,
                        "data": f.read().decode('utf-8', errors='ignore')
                    })

    res = requests.post(
        "https://api.vercel.com/v13/deployments",
        headers={"Authorization": f"Bearer {VERCEL_TOKEN}", "Content-Type": "application/json"},
        json={"name": project_name, "files": files_to_deploy, "projectSettings": {"framework": None}}
    )
    return jsonify(res.json())

# Export buat Vercel
app = app
