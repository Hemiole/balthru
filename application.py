import streamlit as st

analyse_duo = st.Page("frontend.py", title="Analyse de couple", icon="💘")
inscription = st.Page("inscription.py", title="Inscription", icon="📝")
analyse_groupe = st.Page("recherche_dans_groupe.py", title="Analyse de groupe", icon="💕")

pg = st.navigation([analyse_duo, inscription, analyse_groupe])
pg.run()