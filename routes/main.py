from __future__ import annotations

from flask import Blueprint, render_template

from services.crypto_service import CryptoService


main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("index.html", algorithms=CryptoService.algorithms())


@main_bp.get("/chat")
def chat():
    return render_template("chat.html", algorithms=CryptoService.algorithms())


@main_bp.get("/history")
def history():
    return render_template("history.html", algorithms=CryptoService.algorithms())


@main_bp.get("/learn")
def learn():
    return render_template("learn.html")
