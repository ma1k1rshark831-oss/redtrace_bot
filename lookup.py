import json
import subprocess
import os
import re
import urllib.request


def _fetch(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def lookup_username(username: str) -> str:
    username = username.lstrip("@").strip()
    url = f"https://t.me/{username}"
    lines = [f"USERNAME: @{username}"]

    try:
        html = _fetch(url)
    except Exception as e:
        return f"USERNAME: @{username}\nОшибка запроса: {e}"

    m = re.search(r'tgme_page_extra">([^<]+)<', html)
    if m:
        lines.append(f"Тип/детали: {m.group(1).strip()}")

    m = re.search(r'tgme_page_title[^>]*>([^<]+)<', html)
    if m:
        lines.append(f"Имя: {m.group(1).strip()}")

    m = re.search(r'tgme_page_description[^>]*>(.*?)</div>', html, re.S)
    if m:
        desc = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        if desc:
            lines.append(f"Описание: {desc}")

    if 'tgme_page_verified' in html:
        lines.append("Верификация: да")

    m = re.search(r'tgme_page_photo_image[^>]*src="([^"]+)"', html)
    if m:
        lines.append(f"Аватар: {m.group(1)}")

    lines.append(f"Ссылка: {url}")
    return "\n".join(lines)


def lookup_number(number: str) -> str:
    lines = [f"НОМЕР: {number}"]

    try:
        subprocess.run(
            ["phonsint", "-p", number, "-o", "/tmp/phonsint_report.json"],
            capture_output=True, text=True, timeout=60
        )
        if os.path.exists("/tmp/phonsint_report.json"):
            with open("/tmp/phonsint_report.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            lines.append("\n[СОЦСЕТИ / ПРОФИЛЬ]")
            found = False
            if isinstance(data, dict):
                for platform, info in data.items():
                    if isinstance(info, dict) and info.get("registered"):
                        found = True
                        lines.append(f"  {platform}: зарегистрирован")
                        if info.get("name"):
                            lines.append(f"    Имя: {info['name']}")
                        if info.get("email"):
                            lines.append(f"    Email: {info['email']}")
            if not found:
                lines.append("  ничего не найдено")
    except FileNotFoundError:
        lines.append("\n[СОЦСЕТИ] phonsint не установлен")
    except subprocess.TimeoutExpired:
        lines.append("\n[СОЦСЕТИ] таймаут")
    except Exception as e:
        lines.append(f"\n[СОЦСЕТИ] ошибка: {e}")

    if number.startswith("+1") or number.startswith("1"):
        try:
            import usacallerlookup as ucl
            data = ucl.lookup_number(number)
            loc = data.get("location", {})
            complaints = data.get("complaints", {})
            lines.append("\n[США — usacallerlookup]")
            lines.append(f"  Город: {loc.get('city', '—')}, {loc.get('state', '—')}")
            lines.append(f"  Оператор: {loc.get('carrier', '—')}")
            lines.append(f"  Жалоб FTC: {complaints.get('total', 0)}")
        except ImportError:
            pass
        except Exception as e:
            lines.append(f"\n[США] ошибка: {e}")

    clean = number.replace("+", "").replace(" ", "").replace("-", "")
    lines.append("\n[РУЧНАЯ ПРОВЕРКА]")
    lines.append(f"  WhatsApp: https://wa.me/{clean}")
    lines.append(f"  Telegram: https://t.me/+{clean}")
    lines.append(f"  Truecaller: https://www.truecaller.com/search/ru/{clean}")

    return "\n".join(lines)


def lookup_any(query: str) -> str:
    q = query.strip()
    if q.startswith("+") or q.replace(" ", "").replace("-", "").isdigit():
        return lookup_number(q)
    return lookup_username(q)
