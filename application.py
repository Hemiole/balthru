import streamlit as st

analyse_duo = st.Page("pages/frontend.py", title="Analyse de couple", icon="💘")
inscription = st.Page("pages/bigfivetest_inscription.py", title="Inscription", icon="📝")
test_personnalite = st.Page("pages/bigfivetest.py", title="Test de personnalité", icon="🧠")
analyse_groupe = st.Page("pages/recherche_dans_groupe.py", title="Analyse de groupe", icon="💕")
analyse_duo_regression = st.Page("pages/frontend_regression.py", title="Analyse de couple par régression", icon="💘")
analyse_groupe_regression = st.Page("pages/recherche_dans_groupe_regression.py", title="Analyse de groupe par régression", icon="💕")
analyse_groupe_plus = st.Page("pages/analyse_groupe.py", title="Analyse de groupe +", icon="💕")
pg = st.navigation([analyse_duo, inscription, test_personnalite, analyse_groupe, analyse_duo_regression, analyse_groupe_regression, analyse_groupe_plus])
pg.run()