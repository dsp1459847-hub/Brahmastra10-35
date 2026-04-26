import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter

st.set_page_config(page_title="MAYA AI - Deep Consensus Engine", layout="wide")

st.title("MAYA AI 🏆: Deep Consensus Matrix (All Timeframes)")
st.markdown("Yeh AI ek sath **[3, 5, 7, 10, 14, 15, 20, 25, 30]** din ke timeframes par High, Medium aur Low ke parts test karta hai. Phir sabki Voting kara kar sabse takatvar 35 numbers nikalta hai!")

# --- 1. Sidebar ---
st.sidebar.header("📁 Data Settings")
uploaded_file = st.sidebar.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'])
shift_names = ["DS", "FD", "GD", "GL", "DB", "SG", "ZA"]
target_shift_name = st.sidebar.selectbox("🎯 Target Shift", shift_names)
selected_end_date = st.sidebar.date_input("Calculation Date")
max_limit = st.sidebar.slider("Elimination Limit", 2, 5, 4)

if uploaded_file is not None:
    try:
        # --- 2. Data Cleaning ---
        if uploaded_file.name.endswith('.csv'): df = pd.read_csv(uploaded_file)
        else: df = pd.read_excel(uploaded_file)
        
        df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
        df = df.sort_values(by='DATE').reset_index(drop=True)
        for col in shift_names:
            if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce')

        filtered_df = df[df['DATE'].dt.date <= selected_end_date].copy()
        if len(filtered_df) == 0: st.stop()
        
        target_date_next = filtered_df['DATE'].iloc[-1] + timedelta(days=1)

        # --- 3. CORE LOGIC ---
        def get_sub_parts(past_list, limit):
            past_list = [int(x) for x in past_list if pd.notna(x)]
            scores = {n: 0 for n in range(100)}
            eliminated = set()
            
            for days in range(1, len(past_list) + 1):
                sheet = past_list[-days:]
                counts = Counter(sheet)
                if len(counts) == len(sheet) and len(sheet) > 1: eliminated.update(sheet)
                for num, freq in counts.items():
                    if freq >= limit: eliminated.add(num)
                    scores[num] += freq
            
            ranked_nums = sorted(range(100), key=lambda x: scores[x], reverse=True)
            high, medium, low = ranked_nums[0:33], ranked_nums[33:66], ranked_nums[66:100]
            
            sub_parts = {
                "H1": high[0:11],   "H2": high[11:22],  "H3": high[22:33],
                "M1": medium[0:11], "M2": medium[11:22], "M3": medium[22:33],
                "L1": low[0:11],    "L2": low[11:22],   "L3": low[22:34]
            }
            return sub_parts, list(eliminated)

        def get_part_name(num, sub_parts_dict):
            for part_name, num_list in sub_parts_dict.items():
                if num in num_list: return part_name
            return None

        # --- 4. THE VOTING ENGINE ---
        timeframes = [3, 5, 7, 10, 14, 15, 20, 25, 30]
        past_full = filtered_df[target_shift_name].dropna().tolist()
        
        all_timeframe_predictions = []
        jackpot_potentials = []

        with st.spinner("⏳ Sabhi 9 Timeframes ki History aur Patterns check ho rahe hain..."):
            for tf in timeframes:
                if len(past_full) < tf: continue
                
                # Check history for this specific timeframe over last 30 occurrences
                hit_history = {"H1":0, "H2":0, "H3":0, "M1":0, "M2":0, "M3":0, "L1":0, "L2":0, "L3":0}
                
                test_len = min(30, len(past_full) - tf)
                for j in range(len(past_full) - test_len, len(past_full)):
                    actual_j = past_full[j]
                    past_j = past_full[j-tf:j]
                    if len(past_j) < tf: continue
                    
                    sub_parts_j, _ = get_sub_parts(past_j, max_limit)
                    winning_part = get_part_name(actual_j, sub_parts_j)
                    if winning_part:
                        hit_history[winning_part] += 1
                        
                # Best parts for this timeframe
                best_H = max(["H1","H2","H3"], key=lambda k: hit_history[k])
                best_M = max(["M1","M2","M3"], key=lambda k: hit_history[k])
                best_L = max(["L1","L2","L3"], key=lambda k: hit_history[k])
                
                # Predictions for TODAY based on this timeframe
                today_sub_parts, elim_today = get_sub_parts(past_full[-tf:], max_limit)
                tf_preds = today_sub_parts[best_H] + today_sub_parts[best_M] + today_sub_parts[best_L]
                
                all_timeframe_predictions.extend(tf_preds)
                
                # Catch jackpots
                jackpot_potentials.extend([n for n in tf_preds if n in elim_today])

        # --- 5. TALLYING THE VOTES ---
        # Count how many timeframes voted for each number
        number_votes = Counter(all_timeframe_predictions)
        
        # Select Top 35 numbers with the highest consensus (votes)
        final_top_35 = [x[0] for x in number_votes.most_common(35)]
        
        # Divide into Power Tiers (1-11, 12-23, 24-35)
        part_1 = final_top_35[0:11]
        part_2 = final_top_35[11:23]
        part_3 = final_top_35[23:35]
        
        # Real Jackpot numbers (High vote + Eliminated)
        final_jackpots = list(set([n for n in final_top_35 if n in jackpot_potentials]))

        def format_numbers(nums, jackpots, votes_dict):
            nums.sort()
            result = ""
            for n in nums:
                votes = votes_dict.get(n, 0)
                # Show number with small sub-text indicating its votes (e.g., 42_9v)
                if n in jackpots:
                    result += f"<span style='color:red; font-size:22px; font-weight:bold; border:2px solid red; padding:4px; margin:4px; border-radius:4px;'>{n:02d}<sup style='font-size:10px;color:white;'>{votes}v</sup></span> "
                else:
                    result += f"<span style='font-size:20px; font-weight:bold; padding:4px; margin:4px; background:#2e2e2e; border-radius:4px;'>{n:02d}<sup style='font-size:10px;color:lightgreen;'>{votes}v</sup></span> "
            return result

        # --- 6. DISPLAY RESULTS ---
        st.markdown("---")
        st.header(f"💰 Consensus Master Anks ({target_date_next.strftime('%d %B %Y')})")
        st.write("Niche diye gaye anko ke upar jo chota sa **'v'** likha hai, wo batata hai ki 9 mein se kitne Timeframe Engines ne us number ko vote diya hai!")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.success(f"### 🥇 PART 1 (Maximum Votes)\n*(Sabse zyada timeframes ne inhe chuna hai)*")
            st.markdown(format_numbers(part_1, final_jackpots, number_votes), unsafe_allow_html=True)
            
        with col2:
            st.warning(f"### 🥈 PART 2 (Medium Votes)\n*(Average timeframes ki pasand)*")
            st.markdown(format_numbers(part_2, final_jackpots, number_votes), unsafe_allow_html=True)
            
        with col3:
            st.info(f"### 🥉 PART 3 (Lower Votes)\n*(Kam timeframes ki pasand)*")
            st.markdown(format_numbers(part_3, final_jackpots, number_votes), unsafe_allow_html=True)

        if final_jackpots:
            st.error(f"### 🚨 TRAP NUMBERS ({len(final_jackpots)})")
            st.write("Jo numbers **LAL (RED)** rang mein hain, operator wahi se trap lagayega.")

    except Exception as e:
        st.error(f"Error: {e}")
else:
    st.info("👈 Please upload data.")
          
