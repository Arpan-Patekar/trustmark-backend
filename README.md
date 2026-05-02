# TrustMark — Backend

Python FastAPI backend for TrustMark's watermarking and verification engine.

## What it does
- Embeds invisible steganographic watermarks into sports media
- Generates perceptual hash (pHash) fingerprints
- Verifies ownership by extracting watermarks from suspected copies
- Saves asset registry to Firebase Firestore

## Tech Stack
- Python + FastAPI
- invisible-watermark
- imagehash + Pillow
- Firebase Admin SDK

## Frontend Repo
https://github.com/Arpan-Patekar/trustmark

## Setup
1. Clone the repo
2. Run `py -m pip install fastapi uvicorn pillow imagehash python-multipart firebase-admin invisible-watermark`
3. Add your `serviceAccount.json` from Firebase (do NOT commit this)
4. Run `py -m uvicorn main:app --reload`

## Built for
Google Solution Challenge 2026 — Digital Asset Protection Track
