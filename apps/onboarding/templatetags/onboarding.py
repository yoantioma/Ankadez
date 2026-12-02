from django import template
from django.utils.safestring import mark_safe

from ..icones import ICONES

register = template.Library()


@register.simple_tag
def icone(nom, taille=24, couleur='currentColor', epaisseur=2):
    """Icône Lucide en SVG en ligne (tracés repris des maquettes)."""
    return mark_safe(
        f'<svg aria-hidden="true" class="ico" width="{taille}" height="{taille}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{couleur}" stroke-width="{epaisseur}" stroke-linecap="round" stroke-linejoin="round">{ICONES[nom]}</svg>')


@register.simple_tag
def anneau(valeur, taille=96, epaisseur=10, fond='#EEEBFD', trait='#5536E9'):
    """Jauge circulaire des maquettes (score sur 100)."""
    r = (taille - epaisseur) / 2
    c = 2 * 3.14159265 * r
    plein = c * max(0, min(100, valeur)) / 100
    m = taille / 2
    return mark_safe(
        f'<svg aria-hidden="true" width="{taille}" height="{taille}" viewBox="0 0 {taille} {taille}" class="anneau">'
        f'<circle cx="{m}" cy="{m}" r="{r:.1f}" fill="none" stroke="{fond}" stroke-width="{epaisseur}"/>'
        f'<circle cx="{m}" cy="{m}" r="{r:.1f}" fill="none" stroke="{trait}" stroke-width="{epaisseur}" stroke-linecap="round" '
        f'stroke-dasharray="{plein:.1f} {c:.1f}"/></svg>')
