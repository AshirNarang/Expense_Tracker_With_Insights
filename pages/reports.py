import streamlit as st

import ui.report_charts as charts
import ui.report_filters as filters
import ui.results_table as results


tab1, tab2, tab3 = st.tabs(
    ["Summary", "Tables", "Charts"]
)


with tab1:

    filters.show_report_filters()

    results.show_results()


with tab2:

    st.info("Report tables will appear here.")


with tab3:

    st.info("Report charts will appear here.")