"""Detects the question's language and holds the status messages in English and Arabic."""
import re


def detect_language(text: str) -> str:
    """Returns "ar" when the text has more Arabic letters than Latin ones, otherwise "en"."""
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return "ar" if arabic and arabic >= latin else "en"


MESSAGES = {
    "en": {
        "start": "Starting research. [Open the trace]({url})",
        "planned": "Planned {n} searches, running them in parallel:",
        "search_ok": "✅ Search {i} done ({n} sources)",
        "search_failed": "⚠️ Search {i} failed: {error}",
        "all_failed": "❌ Every search failed, so there is no report.",
        "writing": "Collected {n} unique sources. Writing the report...",
        "sending": "Report written. Sending email...",
        "sent": "📧 Email status: **SENT** ({detail})",
        "simulated": "🧪 Email status: **SIMULATED**. Nothing was sent (USE_EMAIL=false)",
        "failed": "❌ Email status: **FAILED**: {detail}",
    },
    "ar": {
        "start": "بدأ البحث. [افتح الـ trace]({url})",
        "planned": "تم التخطيط لـ {n} عمليات بحث، وجارٍ تشغيلها بالتوازي:",
        "search_ok": "✅ البحث {i} انتهى ({n} مصادر)",
        "search_failed": "⚠️ البحث {i} فشل: {error}",
        "all_failed": "❌ كل عمليات البحث فشلت، فلا يوجد تقرير.",
        "writing": "تم جمع {n} مصدر فريد. جارٍ كتابة التقرير...",
        "sending": "تمت كتابة التقرير. جارٍ إرسال الإيميل...",
        "sent": "📧 حالة الإيميل: **تم الإرسال** ({detail})",
        "simulated": "🧪 حالة الإيميل: **محاكاة**، لم يُرسَل شيء (USE_EMAIL=false)",
        "failed": "❌ حالة الإيميل: **فشل**: `{detail}`",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    return MESSAGES[lang][key].format(**kwargs)
