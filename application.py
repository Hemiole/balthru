import streamlit as st

analyse_duo = st.Page("frontend.py", title="Analyse de couple", icon="💘")
inscription = st.Page("bigfivetest_inscription.py", title="Inscription", icon="📝")
test_personnalite = st.Page("bigfivetest.py", title="Test de personnalité", icon="🧠")
analyse_groupe = st.Page("recherche_dans_groupe.py", title="Analyse de groupe", icon="💕")
analyse_duo_regression = st.Page("frontend_regression.py", title="Analyse de couple par régression", icon="💘")
analyse_groupe_regression = st.Page("recherche_dans_groupe_regression.py", title="Analyse de groupe par régression", icon="💕")
pg = st.navigation([analyse_duo, inscription, test_personnalite, analyse_groupe, analyse_duo_regression, analyse_groupe_regression])
pg.run()