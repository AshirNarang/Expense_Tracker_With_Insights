import streamlit as st
import ui.report_charts as charts
import ui.report_filters as filters 
import ui.report_summary as summary
import ui.report_tables as tables 
import ui.results_table as results

tab1, tab2, tab3 = st.tabs(["Summary","Tables","Charts"])

with tab1:
    filters.show_report_filters()
    results.show_results()
    