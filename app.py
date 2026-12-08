import streamlit as st 
import pandas as pd 
import plotly.express as px
import os
import numpy as np
import sqlite3
import yfinance as yf
st.title ("Investment Risk Analyzer")
st.subheader("Calculate Return & Analyze Risk")
DATA_FILE="investments.csv"
DB_FILE="investments.db"
def init_db():
    conn=sqlite3.connect(DB_FILE)
    c=conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS investments(
        ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT,
        Amount REAL,
        Rate REAL,
        Years INTEGER,
        Volatility REAL
        )
    ''')
    conn.commit()
    conn.close()
init_db()
if 'inv_id' not in st.session_state:
    st.session_state.inv_id=1
if 'inv_name' not in st.session_state:
    st.session_state.inv_name="Portfolio Asset"
if 'amount' not in st.session_state:
    st.session_state.amount=10000.0
if 'rate' not in st.session_state:
    st.session_state.rate=10.0
if 'years' not in st.session_state:
    st.session_state.years=5
if 'volatility' not in st.session_state:
    st.session_state.volatility=5.0
if 'rate_val' not in st.session_state:
    st.session_state.rate_val=10.0
if 'vol_val' not in st.session_state:
    st.session_state.vol_val=5.0
def clear_data():
    st.session_state.inv_id=1
    st.session_state.inv_name=""
    st.session_state.amount=0.0
    st.session_state.rate=0.0
    st.session_state.years=1
    st.session_state.volatility=0.0
inv_id =st.number_input("Investment ID", min_value=1,step=1,key='inv_id')
inv_name=st.text_input("Investment Name", key='inv_name')
amount=st.number_input("Investment Amount (Rs.)",min_value=0.0,step=5000.0,key='amount')
rate=st.number_input("Expected Return Rate (%)",min_value=-100.0,step=0.5,value=st.session_state.rate_val)
years = st.slider("Investment Horizon (Years)",min_value=1,max_value=10,key='years')
volatility=st.number_input("Expected Volatility / Risk (%)",min_value=0.0,step=0.5,value=st.session_state.vol_val)
target=st.number_input("Enter Targeted Amount (Rs.)",min_value=0.0,step=10000.0,value=amount*2)
col1,col2,col3,col4=st.columns(4)
with col1:
    analyze_clicked = st.button("Analyze Investment")
with col2:
    save_clicked=st.button("Save Investment")
with col3:
    st.button("Clear Data",on_click=clear_data)
with col4:
    fetch_clicked=st.button("Fetch Stock Data")
if fetch_clicked:
    if inv_name.strip() != "":
        try:
            import requests
            session=requests.Session()
            session.headers.update({'User-Agent':'Mozilla/5.0'})
            stock=yf.Ticker(inv_name.strip())
            df_stock=stock.history(period="1y")
            if not df_stock.empty:
                df_stock['Daily Return']=df_stock['Close'].pct_change()
                mean_daily_return=df_stock['Daily Return'].mean()
                annual_return=mean_daily_return * 252 * 100
                daily_volatility=df_stock['Daily Return'].std()
                annual_volatility=daily_volatility * (252 ** 0.5) * 100
                st.session_state.rate_val=round(float(annual_return),2)
                st.session_state.vol_val=round(float(annual_volatility),2)
                st.success(f"Fetched 1-year data for {inv_name.upper()} successfully!")
                st.rerun()
            else:
                st.error("No historical data found for this ticker.")
        except Exception as e:
            st.error(f"Error fetching data: {e}")
    else:
        st.warning("Please enter a stock ticker in 'Investment Name' first")
if save_clicked:
    if inv_name.strip()=="":
        st.error("Please enter a valid Investment Name before saving.")
    else:
        conn=sqlite3.connect(DB_FILE)
        c=conn.cursor()
        c.execute(
            '''
            INSERT INTO investments (Name, Amount, Rate, Years, Volatility)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (inv_name,amount,rate,years,volatility)
        )
        conn.commit()
        conn.close()
        st.success(f"Investment '{inv_name}' saved successfully!")
if analyze_clicked:
    total= amount * ((1 + rate/100) ** years)
    profit = total - amount
    st.success(f"Expected Return Amount: Rs. {profit:,.2f}")
    st.info(f"Total Value After Return: Rs. {total:,.2f}")
    best_rate=rate + volatility
    worst_rate=max(0,rate - volatility)
    best_total=amount * ((1 + best_rate/100) ** years)
    worst_total=amount * ((1 + worst_rate/100) ** years)
    best_profit = best_total - amount
    worst_profit = worst_total - amount
    st.markdown("Scenario Analysis")
    col_s1,col_s2,col_s3=st.columns(3)
    with col_s1:
        st.success("Best Case")
        st.write(f"**Rate:** {best_rate:.1f}%")
        st.write(f"**Profit:** Rs. {best_profit:,.2f}")
        st.write(f"**Total:** Rs. {best_total:,.2f}")
    with col_s2:
        st.info("Expected Case")
        st.write(f"**Rate:** {rate:.1f}%")
        st.write(f"**Profit:** Rs. {profit:,.2f}")
        st.write(f"**Total:** Rs. {total:,.2f}")
    with col_s3:
        st.error("Worst Case")
        st.write(f"**Rate:** {worst_rate:.1f}%")
        st.write(f"**Profit:** Rs. {worst_profit:,.2f}")
        st.write(f"**Total:** Rs. {worst_total:,.2f}")
    st.markdown("Risk Level")
    if volatility >= 20:
        st.error("High Risk")
    elif volatility >= 10:
        st.warning("Medium Risk")
    else:
        st.success("Low Risk")
    if amount > 100000:
        st.warning("High Capital Allocation")
    else:
        st.success("Normal Capital Allocation")
    risk_score = volatility * 2.5
    if amount > 500000:
        risk_score += 25
    elif amount > 100000:
        risk_score += 15
    if years > 7:
        risk_score += 10
    elif years > 5:
        risk_score += 5
    risk_score=min(100,risk_score)
    st.markdown("Risk Score")
    st.progress(int(risk_score)/100)
    if risk_score >= 70:
        st.error(f"Risk Score: {risk_score:.1f}/100 -> High Risk")
    elif risk_score >= 40:
        st.warning(f"Risk Score: {risk_score:.1f}/100 -> Medium Risk")
    else:
        st.warning(f"Risk Score: {risk_score:.1f}/100 -> low Risk")
    risk_free_rate=6.5
    if volatility > 0:
        sharp_ratio=(rate - risk_free_rate) / volatility
    else:
        sharp_ratio=0
    st.markdown("Sharpe Ratio")
    st.metric("Sharpe Ratio",f"{sharp_ratio:.2f}")
    if sharp_ratio > 1:
        st.success("Good risk-adjusted return")
    elif sharp_ratio > 0.5:
        st.info("Average risk-adjusted return")
    else:
        st.warning("Low risk-adjusted return")
    np.random.seed(42)
    peak=amount
    max_dd=0.0
    curr=amount
    for y in range(1,years + 1):
        yearly_ret=np.random.normal(loc=rate, scale=volatility)
        curr=max(0.0,curr*(1+yearly_ret/100))
        if curr > peak:
            peak=curr
        dd=((peak-curr)/peak)*100 if peak > 0 else 0.0
        if dd > max_dd:
            max_dd=dd
    st.markdown("Max Drawdown")
    st.metric("Max Drawdown",f"{max_dd:.2f}%")
    if max_dd < 10:
        st.success("stable")
    elif max_dd < 25:
        st.warning("Moderate Drawdown")
    else:
        st.error("Risky")
    st.markdown("Possible Future Results")
    np.random.seed(42)
    simulations=1000
    final_values=[]
    for i in range(simulations):
        random_return=np.random.normal(loc=rate,scale=volatility)
        random_return=max(0,random_return)
        final_val= amount * ((1 + random_return/100) ** years)
        final_values.append(final_val)
    final_values=np.array(final_values)
    avg_sim=np.mean(final_values)
    best_5=np.percentile(final_values,95)
    worst_5=np.percentile(final_values,5)
    prob_loss=(np.sum(final_values<amount)/simulations) * 100
    col_mc1,col_mc2,col_mc3,col_mc4=st.columns(4)
    with col_mc1:
        st.metric("Average Outcome",f"Rs. {avg_sim:,.0f}")
    with col_mc2:
        st.metric("Best 5% Case",f"Rs. {best_5:,.0f}")
    with col_mc3:
        st.metric("Worst 5% Case",f"Rs. {worst_5:,.0f}")
    with col_mc4:
        st.metric("Chance of Loss",f"{prob_loss:.1f}%")
    fig_hist=px.histogram(
        final_values,
        nbins=30,
        title="Distribution of Possible Outcomes",
        labels={"Value":"Final Portfolio Value (Rs.)","count":"Number of Times"}
    )
    fig_hist.update_layout(showlegend=False)
    st.plotly_chart(fig_hist,use_container_width=True)
    shortfall_from_avg=max(0.0,avg_sim - worst_5)
    shortfall_pct=(shortfall_from_avg/avg_sim*100) if avg_sim > 0 else 0.0
    st.markdown("Worst-Case Spread (5%)")
    st.metric(
        label="Gap Below Average Outcome",
        value=f"Rs. {shortfall_from_avg:,.0f}",
        delta=f"-{shortfall_pct:.1f}% vs avg",
        delta_color="inverse"
    )
    median_sim=np.percentile(final_values, 50)
    win_rate = (np.sum(final_values > amount) / simulations) * 100 if simulations > 0 else 0.0
    st.markdown("### Median & Gain Probability")
    col_m_out1, col_m_out2 = st.columns(2)
    with col_m_out1:
        st.metric("Median Outcome (50%)",f"Rs. {median_sim:,.0f}")
    with col_m_out2:
        st.metric("Gain Chance (> Initial)",f"{win_rate:.1f}%")
    st.markdown("Target Amount Checker")
    if target > 0:
        prob_target=(np.sum(final_values >= target) /simulations) * 100
        st.metric("Chances of reaching the target",f"{prob_target:.1f}%")
        if prob_target >= 70:
            st.success("Good Chance")
        elif prob_target >= 40:
            st.warning("Medium Chance")
        else:
            st.error("Hard Chance")
    st.markdown("Project Growth Over Time")
    best_rate=rate + volatility
    worst_rate=max(0,rate - volatility)
    growth_data = []
    curr_expected=amount
    curr_best=amount
    curr_worst=amount
    for y in range(1,years + 1):
        curr_expected += (curr_expected * rate) / 100
        curr_best += (curr_best * best_rate) / 100
        curr_worst += (curr_worst * worst_rate) / 100
        growth_data.append({"Year": f"Year {y}","Expected": curr_expected,"Best Case":curr_best,"Worst Case":curr_worst})
    df_growth = pd.DataFrame(growth_data)
    fig=px.line(
        df_growth,
        x="Year",y=["Expected","Best Case","Worst Case"],title=f"Growth Projection:{inv_name}",markers=True,
    )
    fig.update_layout(yaxis_title="Portfolio Value (Rs.)")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("Historical Backtesting & Rolling Risk")
    if inv_name.strip() != "":
        try:
            hist_data=yf.Ticker(inv_name.strip()).history(period="2y")
            if not hist_data.empty and len(hist_data) > 35:
                hist_data["Daily Return"]=hist_data["Close"].pct_change()
                clean_returns=hist_data["Daily Return"].dropna()
                hist_var_95=abs(np.percentile(clean_returns,5)) * 100
                var_loss_amount=amount * (hist_var_95 / 100)
                hist_data["Rolling_Vol"]=(
                    hist_data["Daily Return"].rolling(window=30).std() * (252 ** 0.5) * 100
                )
                col_h1,col_h2=st.columns(2)
                with col_h1:
                    st.metric(
                        label="Daily Historical VaR (95%)",
                        value=f"{hist_var_95:.2f}%",
                        delta=f"-Rs. {var_loss_amount:,.0f} max 1-day loss",
                        delta_color="inverse"
                    )
                with col_h2:
                    latest_roll_vol=hist_data["Rolling_Vol"].dropna().iloc[-1]
                    st.metric(
                        label="Current 30-Day Rolling Volatility",
                        value=f"{latest_roll_vol:.2f}%"
                    )
                fig_roll=px.line(
                    hist_data.dropna(subset=["Rolling_Vol"]),
                    y="Rolling_Vol",
                    title=f"30-Day Rolling Annualized Volatility: {inv_name.upper()}"
                )
                fig_roll.update_layout(
                    xaxis_title="Date",
                    yaxis_title="Annualized Volatility (%)"
                )
                st.plotly_chart(fig_roll,use_container_width=True)
            else:
                st.info("Enter a valid stock ticker in 'Investment Name'(e.g., AAPL, TCS.NS) to view historical backtesting.")
        except Exception:
            st.info("Historical backtestin unavailable for this name.")
conn=sqlite3.connect(DB_FILE)
saved_df=pd.read_sql_query("SELECT * FROM investments",conn)
conn.close()
if not saved_df.empty:
    total_invested=saved_df["Amount"].sum()
    avg_rate=saved_df["Rate"].mean()
    avg_volatility=saved_df["Volatility"].mean()
    col_m1,col_m2,col_m3,col_m4=st.columns(4)
    with col_m1:
        st.metric(label="Total Invested Amount",value=f"Rs. {total_invested:,.2f}")
    with col_m2:
        st.metric(label="Average Return Rate",value=f"{avg_rate:.2f}%")
    with col_m3:
        st.metric(label="Average Volatility",value=f"{avg_volatility:.2f}%")
    with col_m4:
        st.metric(label="Total Saved Assets",value=len(saved_df))
st.markdown("Saved Investments")
st.dataframe(saved_df,use_container_width=True)
if not saved_df.empty:
    csv=saved_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Portfolio as CSV",
        data=csv,
        file_name="my_portfolio.csv",
        mime="text/csv"
    )
    if not saved_df.empty and saved_df["Name"].nunique() >= 2:
        st.markdown("Portfolio Correlation Matrix")
        tickers=[
            str(t).strip().upper()
            for t in saved_df["Name"].dropna().unique()
            if str(t).strip() != ""
        ]
        returns_dict={}
        for ticker in tickers:
            try:
                hist=yf.Ticker(ticker).history(period="1y")
                if not hist.empty and len(hist)>20:
                    returns_dict[ticker]=hist["Close"].pct_change()
            except Exception:
                pass
        if len(returns_dict) >= 2:
            returns_df=pd.DataFrame(returns_dict).dropna()
            if not returns_df.empty and returns_df.shape[1] >= 2:
                corr_matrix=returns_df.corr()
                fig_corr=px.imshow(
                    corr_matrix,
                    text_auto=".2f",
                    aspect="auto",
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    title="1-Year Daily Return Correlation Heatmap"
                )
                st.plotly_chart(fig_corr,use_container_width=True)
            else:
                st.info("Not enough overlapping trading data to compute correlation.")
        else:
            st.info("Save at least 2 stock tickers to see correlation.")
st.markdown("Compare Two Investments")
if not saved_df.empty and len(saved_df) >= 2:
    col_c1,col_c2=st.columns(2)
    with col_c1:
        inv1=st.selectbox("Select First Investment",saved_df["Name"].unique(),key="comp1")
    with col_c2:
        inv2=st.selectbox("Select Second Investment",saved_df["Name"].unique(),key="comp2")
    if inv1 != inv2:
        row1=saved_df[saved_df["Name"]==inv1].iloc[0]
        row2=saved_df[saved_df["Name"]==inv2].iloc[0]
        def get_final_value(row):
            return row["Amount"] * ((1 + row["Rate"]/100) ** row["Years"])
        val1=get_final_value(row1)
        val2=get_final_value(row2)
        st.markdown("Comparison Result")
        comp_col1,comp_col2=st.columns(2)
        with comp_col1:
            st.info(f"**{inv1}**")
            st.write(f"Amount: Rs. {row1['Amount']:,.0f}")
            st.write(f"Rate: {row1['Rate']}%")
            st.write(f"Years: {row1['Years']}")
            st.write(f"Volatility: {row1['Volatility']}%")
            st.write(f"Final Value: Rs. {val1:,.2f}")
        with comp_col2:
            st.info(f"**{inv2}**")
            st.write(f"Amount: Rs. {row2['Amount']:,.0f}")
            st.write(f"Rate: {row2['Rate']}%")
            st.write(f"Years: {row2['Years']}")
            st.write(f"Volatility: {row2['Volatility']}%")
            st.write(f"Final Value: Rs. {val2:,.2f}")
        if val1 > val2:
            st.success(f"Winner based on Final Value: **{inv1}**")
        elif val2 > val1:
            st.success(f"Winner based on Final Value: **{inv2}**")
        else:
            st.warning("Both have same Final Value")
    else:
            st.warning("Please select two different investments")
else:
    st.info("At least 2 investments required for comparison")
if not saved_df.empty:
    st.markdown("Asset Allocation Breakdown")
    fig_pie=px.pie(saved_df,values="Amount",names="Name",title="Portfolio Asset Allocation by Amount",hole=0.4)
    fig_pie.update_traces(textinfo='percent+label')
    st.plotly_chart(fig_pie,use_container_width=True)
    st.markdown("Risk vs Return Analysis")
    fig_risk=px.scatter(
        saved_df,
        x="Volatility",
        y="Rate",
        size="Amount",
        color="Name",
        hover_data=["ID","Amount"],
        title="Investment Risk vs Expected Return",
        size_max=50
    )
    fig_risk.update_layout(
        xaxis_title="Risk (Volatility %)",
        yaxis_title="Expected Return (%)"
    )
    st.plotly_chart(fig_risk,use_container_width=True)
st.markdown("DELETE Investments")
if not saved_df.empty:
    del_id=st.selectbox("Select Investment ID to Delete",saved_df["ID"].unique(),key="del_select")
    col_del1,col_del2=st.columns(2)
    with col_del1:
        if st.button("Delete Selected Record",key="btn_delete_one"):
            conn=sqlite3.connect(DB_FILE)
            c=conn.cursor()
            c.execute("DELETE FROM investments WHERE ID = ?",(del_id,))
            conn.commit()
            conn.close()
            st.success(f"Record with ID {del_id} deleted successfully!")
            st.rerun()
    with col_del2:
        if st.button("Delete All Saved Data",key="btn_delete_all"):
            conn=sqlite3.connect(DB_FILE)
            c=conn.cursor()
            c.execute("DELETE FROM investments")
            conn.commit()
            conn.close()
            st.success("All Saved Investments deleted successfully!")
            st.rerun()
else:
    st.info("No investments to delete.")