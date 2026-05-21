# Push Portofolio ke GitHub — Step by Step

> File `.gitignore` sudah disiapkan. Tinggal jalankan command di bawah dari terminal/PowerShell.

## 1. Buat repository kosong di GitHub

1. Buka https://github.com/new
2. Repository name: **`customer-segmentation-rfm`** (atau bebas)
3. Description: *Customer segmentation portfolio using RFM analysis + K-Means clustering on UCI Online Retail dataset*
4. Pilih **Public** (biar bisa dilihat recruiter)
5. **JANGAN** centang "Initialize with README" / .gitignore / license — biarkan kosong
6. Klik **Create repository**
7. Copy URL repo-nya (contoh: `https://github.com/filza/customer-segmentation-rfm.git`)

## 2. Jalankan command ini di terminal

Buka **PowerShell** (atau Git Bash) di Windows, lalu copy-paste:

```powershell
# Pindah ke folder portofolio
cd "$env:USERPROFILE\Documents\Claude\Customer_Segmentation_Portfolio"

# (Hapus .git lama jika ada — folder ini sempat di-init dari sandbox)
Remove-Item -Recurse -Force .git -ErrorAction SilentlyContinue

# Init repo lokal
git init -b main

# Set identity (sesuaikan kalau perlu)
git config user.name "Filza"
git config user.email "dikaputrafilza03@gmail.com"

# Stage semua file (kecuali yang di-ignore)
git add .

# Lihat dulu apa yang akan di-commit
git status

# Commit
git commit -m "Initial commit: Customer Segmentation portfolio (RFM + K-Means)"

# Hubungkan ke GitHub (ganti URL di bawah dengan URL repo-mu)
git remote add origin https://github.com/USERNAME/customer-segmentation-rfm.git

# Push ke GitHub
git push -u origin main
```

> Saat `git push`, GitHub akan minta authentication. Sekarang GitHub tidak terima password
> biasa — gunakan **Personal Access Token (PAT)** atau **GitHub CLI**. Lihat bagian 3.

## 3. Authentication — pilih salah satu

### Opsi A — GitHub CLI (paling gampang)
```powershell
# Install dulu kalau belum: winget install GitHub.cli
gh auth login
# Pilih: GitHub.com → HTTPS → Login with web browser → ikuti instruksi
# Setelah login, git push akan auto-authenticate
```

### Opsi B — Personal Access Token
1. Buka https://github.com/settings/tokens/new
2. Note: `cowork-portfolio-push`
3. Expiration: 30 hari
4. Scopes: centang **repo**
5. Generate → copy token (mulai dengan `ghp_...`)
6. Saat `git push`, isi:
   - Username: GitHub username kamu
   - Password: **paste PAT** (bukan password GitHub)

## 4. Cek hasilnya

Setelah push berhasil, buka URL repo-mu — semua file (PPT, PDF, scripts, figures, outputs)
akan muncul. README.md akan otomatis di-render sebagai landing page.

## 5. Polish untuk Recruiter (opsional tapi recommended)

### A. Pin repo di profil GitHub
Buka profil GitHub-mu → tab Customize → klik "Pin" → pilih repo ini.

### B. Tambah topics
Di halaman repo: klik gear icon di sebelah "About" → tambahkan topics:
`data-science`, `customer-segmentation`, `rfm-analysis`, `kmeans-clustering`,
`python`, `pandas`, `scikit-learn`, `portfolio`

### C. Set description
Di About section: *"E-commerce customer segmentation using RFM + K-Means clustering — 4.3K customers segmented into 4 actionable groups."*

### D. Tambah screenshot ke README (optional)
Edit `README.md`, sisipkan beberapa gambar dari folder `figures/`:

```markdown
## Sample Visualizations

![Cluster PCA](figures/06_pca_clusters.png)
![Segment Revenue](figures/08_segment_size_revenue.png)
```

---

Selamat — portofolio sudah online! 🎉
