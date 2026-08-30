import os
import sys
import json
import shutil

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def fix_pages():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_pages_dir = os.path.join(base_dir, "powerbi", "telecom_analytics.Report", "definition", "pages")

    if os.path.exists(report_pages_dir):
        shutil.rmtree(report_pages_dir)
    os.makedirs(report_pages_dir, exist_ok=True)

    # 1. pages.json
    pages_meta = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [
            "page_01_resumen",
            "page_02_auditoria",
            "page_03_cobranzas"
        ],
        "activePageName": "page_01_resumen"
    }
    with open(os.path.join(report_pages_dir, "pages.json"), "w", encoding="utf-8") as f:
        json.dump(pages_meta, f, indent=2, ensure_ascii=False)

    # 2. Las 3 páginas limpias
    pages = [
        ("page_01_resumen", "📊 Resumen Ejecutivo"),
        ("page_02_auditoria", "🛡️ Revenue Assurance"),
        ("page_03_cobranzas", "💳 Cartera & Cobranzas")
    ]

    for p_id, p_title in pages:
        p_dir = os.path.join(report_pages_dir, p_id)
        os.makedirs(p_dir, exist_ok=True)
        p_json = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": p_id,
            "displayName": p_title,
            "displayOption": "FitToPage",
            "height": 1080,
            "width": 1920
        }
        with open(os.path.join(p_dir, "page.json"), "w", encoding="utf-8") as f:
            json.dump(p_json, f, indent=2, ensure_ascii=False)

    print("[SUCCESS] 3 Paginas ejecutivas limpias creadas exitosamente.")

if __name__ == "__main__":
    fix_pages()
