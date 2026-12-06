"""Icone SVG in linea (tratto, 24x24), senza librerie esterne né stili inline."""

from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

ICONE = {
    "cruscotto": '<path d="M3 3v18h18"/><path d="M7 16v2M12 11v7M17 6v12"/>',
    "scadenziario": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h2M8 17h2M14 14h2"/>',
    "fatture": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    "ricevute": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "clienti": '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2M16 3.13a4 4 0 0 1 0 7.75M22 21v-2a4 4 0 0 0-3-3.87"/>',
    "ddt": '<path d="M1 4h14v12H1z"/><path d="M15 8h4l4 4v4h-8z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
    "articoli": '<path d="M20.59 13.41 13.42 20.58a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><circle cx="7" cy="7" r="1.5"/>',
    "magazzino": '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5M12 13v8"/>',
    "azienda": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
    "impostazioni": '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>',
    "posta": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
    "chiave": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
    "esci": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>',
}


@register.simple_tag
def icona(nome):
    return format_html(
        '<svg class="icona" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{}</svg>',
        mark_safe(ICONE[nome]),  # noqa: S308 - testo fisso definito qui sopra
    )


@register.simple_tag(takes_context=True)
def voce_menu(context, nome_url, icona_nome, etichetta, prefisso):
    """Voce del menu: icona con etichetta per lettori di schermo e suggerimento al passaggio del mouse."""
    from django.urls import reverse

    request = context.get("request")
    # Più prefissi separati da "|"; "=" davanti indica il percorso esatto.
    percorso = request.path if request else ""
    attiva = any(
        percorso == p[1:] if p.startswith("=") else percorso.startswith(p) for p in prefisso.split("|") if p
    )
    return format_html(
        '<a href="{}" class="voce{}" data-etichetta="{}" aria-label="{}"{}>{}</a>',
        reverse(nome_url), " attiva" if attiva else "", etichetta, etichetta,
        mark_safe(' aria-current="page"') if attiva else "", icona(icona_nome),
    )
