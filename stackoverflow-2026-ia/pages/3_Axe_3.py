"""Axe 3 — Confiance dans l'IA. Responsable : Ayoub CHABBA."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data, population  # noqa: E402
from src.axes import axe_3  # noqa: E402
from ui_style import appliquer, hero  # noqa: E402

VIOLET = "#6841B8"
PALETTE = ["#2B1757", "#6A3FBF", "#8D6DE0", "#D9C8FF", "#D9C8FF", "#F6F3FF"]

st.set_page_config(page_title="Axe 3 · Confiance", page_icon="◆", layout="wide")
appliquer()

st.markdown("""
<style>
.badge {display:inline-block;background:#6841B8;color:#fff;border-radius:12px;padding:3px 12px;font-size:13px;font-weight:600;}
.kpi {display:flex;gap:14px;align-items:center;background:#fff;border-radius:18px;padding:16px 18px;box-shadow:0 4px 18px rgba(75,31,143,.10);}
.kpi-icon {width:52px;height:52px;min-width:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px;}
.kpi-val {font-size:30px;font-weight:700;color:#2B1757;line-height:1.1;}
.kpi-lab {font-size:13px;color:#5b5470;}
.retenir-item {display:flex;gap:10px;align-items:flex-start;font-size:14px;color:#2B1757;line-height:1.4;}
.callout {background:#2B1757;color:#fff;border-radius:16px;padding:18px 20px;font-size:15px;line-height:1.6;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Chargement de l'enquête…")
def charger():
    return data.charger_reponses(2026)


try:
    brut = charger()
except (FileNotFoundError, ValueError) as erreur:
    st.error(str(erreur))
    st.stop()

france = st.sidebar.toggle("France seulement")
df = population.filtrer_france(brut) if france else brut
zone = "France" if france else "Monde"
MENTION = population.MENTION_VOLONTAIRES


def pct_de(colonne, modalites):
    recodees = axe_3.recoder(df[colonne], colonne).dropna()
    n = len(recodees)
    return (100 * recodees.isin(modalites).mean() if n else float("nan")), n


def legende(colonne):
    utiles = df[axe_3.recoder(df[colonne], colonne).notna()]
    return population.decrire(utiles, f"Répondants ({zone})", 2026, colonne).libelle()


def barres(table):
    fig = px.bar(table, x="pct", y="modalité", orientation="h",
                 text=table["pct"].map(lambda v: f"{v:.0f} %"))
    fig.update_traces(marker_color=VIOLET, textposition="outside", cliponaxis=False)
    fig.update_yaxes(categoryorder="array", categoryarray=table["modalité"][::-1].tolist(), title="")
    fig.update_xaxes(title="% des répondants", ticksuffix=" %")
    fig.update_layout(margin=dict(l=10, r=30, t=10, b=10), height=max(300, 50 * len(table) + 80))
    return fig


def kpi(icone, couleur, valeur, libelle):
    st.markdown(
        f'<div class="kpi"><div class="kpi-icon" style="background:{couleur}">{icone}</div>'
        f'<div><div class="kpi-val">{valeur}</div><div class="kpi-lab">{libelle}</div></div></div>',
        unsafe_allow_html=True)


# En-tête
hero("Axe 3", "Confiance dans l'IA", "Peut-on confier son travail à l'intelligence artificielle ? Comment les développeurs perçoivent l'IA, lui font confiance et l'utilisent sur des tâches complexes.")
st.caption(f"Zone : {zone} · Enquête 2026 · {MENTION}")

# Indicateurs clés
conf, n_conf = pct_de("AITrust", axe_3.CONFIANCE)
cond, _ = pct_de("AITrust", {"Confiant si vérifiable"})
fav, _ = pct_de("AISentiment", {"Très favorable", "Favorable"})
bien, _ = pct_de("AIComplex", {"Très bien", "Bien"})
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi("●", "#6841B8", f"{conf:.0f} %", "font confiance (très ou plutôt confiant)")
with k2:
    kpi("●", "#E8925A", f"{cond:.0f} %", "confiance si la réponse est vérifiable")
with k3:
    kpi("●", "#3FAF7F", f"{fav:.0f} %", "ont une opinion favorable de l'IA")
with k4:
    kpi("●", "#8D6DE0", f"{bien:.0f} %", "jugent l'IA bien à très bien sur tâches complexes")

# Repères
st.write("")
r1, r2, r3 = st.columns(3)
taille = max(len(df), 1)
r1.metric("Répondants dans le périmètre", f"{len(df):,}".replace(",", " "))
r2.metric("Ont répondu à la question de confiance", f"{n_conf:,}".replace(",", " "),
          f"{100 * n_conf / taille:.0f} % du périmètre")
r3.metric("Pays représentés", f"{df['Country'].nunique():,}".replace(",", " ")
          if "Country" in df.columns else "—")

# Première rangée
st.write("")
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.markdown("**Confiance dans les réponses de l'IA**")
        table, _ = axe_3.distribution(df, "AITrust")
        st.plotly_chart(barres(table), key="a3_trust")
        st.caption("" + legende("AITrust"))
        with st.expander("Voir les données"):
            st.dataframe(table, hide_index=True)

with c2:
    with st.container(border=True):
        st.markdown("**Opinion sur l'IA**")
        table, _ = axe_3.distribution(df, "AISentiment")
        fig = px.pie(table, names="modalité", values="n", hole=0.6, color_discrete_sequence=PALETTE)
        fig.update_traces(textinfo="percent", textposition="outside")
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380,
                          legend=dict(orientation="v", font=dict(size=12)))
        fig.add_annotation(text=f"<b>{fav:.0f} %</b><br>favorable", x=0.5, y=0.5,
                           xref="paper", yref="paper", showarrow=False, font=dict(size=18, color="#2B1757"))
        st.plotly_chart(fig, key="a3_sent")
        st.caption("" + legende("AISentiment"))
        with st.expander("Voir les données"):
            st.dataframe(table, hide_index=True)

# Deuxième rangée
h1, h2 = st.columns(2)
with h1:
    with st.container(border=True):
        st.markdown("**IA et tâches complexes**")
        table, _ = axe_3.distribution(df, "AIComplex")
        st.plotly_chart(barres(table), key="a3_complex")
        st.caption("" + legende("AIComplex"))
        with st.expander("Voir les données"):
            st.dataframe(table, hide_index=True)

with h2:
    with st.container(border=True):
        st.markdown("**Solde de confiance par taille d'organisation**")
        solde = axe_3.solde_par_groupe(df, "OrgSize")
        if solde.empty:
            st.info("Aucun groupe n'atteint 30 répondants.")
        else:
            fig2 = px.bar(solde, x="solde", y="groupe", orientation="h",
                          text=solde["solde"].map(lambda v: f"{v:+.0f}"))
            fig2.update_traces(marker_color=VIOLET, textposition="outside", cliponaxis=False)
            fig2.update_yaxes(categoryorder="total ascending", title="")
            fig2.update_xaxes(title="Solde (points de %)", zeroline=True)
            fig2.update_layout(margin=dict(l=10, r=30, t=10, b=10), height=max(300, 45 * len(solde) + 80))
            st.plotly_chart(fig2, key="a3_solde")
            st.caption(f"Répondants ({zone}) · Enquête 2026 · groupes de 30 répondants ou plus.")
            with st.expander("Voir les données"):
                st.dataframe(solde, hide_index=True)

# Croisement opinion x confiance
st.write("")
st.markdown("### Croisement : opinion et confiance")
with st.container(border=True):
    st.markdown("**Confiance selon l'opinion sur l'IA** (chaque ligne totalise 100 %)")
    tab = axe_3.croisement(df, "AISentiment", "AITrust")
    fig3 = px.imshow(tab, text_auto=".0f", aspect="auto",
                     color_continuous_scale=["#F3EEFB", "#6841B8", "#2D1B59"],
                     labels=dict(x="Confiance", y="Opinion", color="%"))
    fig3.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=380)
    st.plotly_chart(fig3, key="a3_croise")
    utiles = df[axe_3.recoder(df["AISentiment"], "AISentiment").notna()
                & axe_3.recoder(df["AITrust"], "AITrust").notna()]
    st.caption("" + population.decrire(utiles, f"Répondants ({zone})", 2026, "AITrust").libelle())
    with st.expander("Voir les données"):
        st.dataframe(tab.round(1), use_container_width=False)

# Profils
st.write("")
st.markdown("### Confiance selon le profil")
PROFILS = {"Age": "Âge", "OrgSize": "Taille de l'organisation", "Country": "Pays", "EdLevel": "Niveau d'études"}
disponibles = {k: v for k, v in PROFILS.items() if k in df.columns}
if not disponibles:
    st.info("Aucune colonne de profil disponible dans le fichier.")
else:
    with st.container(border=True):
        profil = st.selectbox("Profil", list(disponibles), format_func=disponibles.get, key="a3_profil")
        solde_p = axe_3.solde_par_groupe(df, profil)
        if solde_p.empty:
            st.info("Aucun groupe de ce profil n'atteint 30 répondants.")
        else:
            # On garde les 15 groupes les plus nombreux, pour rester lisible
            affiche = solde_p.nlargest(15, "n_groupe").sort_values("solde", ascending=False)
            fig4 = px.bar(affiche, x="solde", y="groupe", orientation="h",
                          text=affiche["solde"].map(lambda v: f"{v:+.0f}"),
                          hover_data={"n_groupe": True, "% confiants": ":.0f", "% méfiants": ":.0f"})
            fig4.update_traces(marker_color=VIOLET, textposition="outside", cliponaxis=False)
            fig4.update_yaxes(categoryorder="total ascending", title="")
            fig4.update_xaxes(title="Solde (points de %)", zeroline=True)
            fig4.update_layout(margin=dict(l=10, r=30, t=10, b=10), height=max(300, 40 * len(affiche) + 80))
            st.plotly_chart(fig4, key="a3_profil_fig")
            st.caption(f"Répondants ({zone}) · Enquête 2026 · {disponibles[profil]} · "
                       "15 groupes les plus nombreux, groupes de 30 répondants ou plus.")
            with st.expander("Voir les données"):
                st.dataframe(solde_p, hide_index=True)

# À retenir
st.write("")
st.markdown("### À retenir")
table_conf, _ = axe_3.distribution(df, "AITrust")
top = table_conf.sort_values("pct", ascending=False).iloc[0]
with st.container(border=True):
    a, b, c = st.columns(3)
    a.markdown(f'<div class="retenir-item">● <div>{fav:.0f} % ont une opinion favorable de l\'IA.</div></div>',
               unsafe_allow_html=True)
    b.markdown(f'<div class="retenir-item">● <div>La réponse la plus citée sur la confiance est « {top["modalité"]} » ({top["pct"]:.0f} %).</div></div>',
               unsafe_allow_html=True)
    c.markdown(f'<div class="retenir-item">● <div>{bien:.0f} % jugent l\'IA bien à très bien sur les tâches complexes.</div></div>',
               unsafe_allow_html=True)
st.write("")
st.markdown(
    f'<div class="callout">Une large majorité trouve l\'IA utile, mais la confiance reste conditionnée à la vérification : '
    f'seuls {conf:.0f} % déclarent lui faire confiance franchement.</div>',
    unsafe_allow_html=True)

# Méthode
st.write("")
with st.expander("Méthode, population et limites"):
    st.markdown(f"- **Population** : {zone}, enquête 2026, répondants volontaires. {MENTION}")
    st.markdown("- **Font confiance** : très confiants + plutôt confiants. « Se méfient » : plutôt méfiants. "
                "« Confiant si vérifiable », « Confiance limitée » et « Ne sait pas » ne sont dans aucun de ces deux groupes.")
    st.markdown("- **Solde** = % qui font confiance − % qui se méfient, calculé par groupe (30 répondants minimum).")
    st.markdown("- **Comparaison avec 2025** : non disponible. La question de confiance a changé de libellés entre les deux enquêtes.")
    st.markdown("- **Recodage** : les réponses de l'enquête sont ramenées aux modalités ci-dessous.")
    regles = pd.DataFrame(
        [(question, motif, libelle) for question, liste in axe_3.RECODAGE.items() for motif, libelle in liste],
        columns=["question", "motif (regex sur la réponse)", "modalité"])
    st.dataframe(regles, hide_index=True)
