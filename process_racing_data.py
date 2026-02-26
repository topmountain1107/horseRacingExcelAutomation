import pandas as pd
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Get script directory (handle PyInstaller)
if getattr(sys, 'frozen', False):
    SCRIPT_DIR = os.path.dirname(sys.executable)
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_FOLDER = os.path.join(SCRIPT_DIR, 'data')
OUTPUT_FILE = os.path.join(SCRIPT_DIR, 'Racing_Output.xlsx')

def load_csv_files():
    files = {}
    if not os.path.exists(INPUT_FOLDER):
        raise FileNotFoundError(f"Data folder not found: {INPUT_FOLDER}\nPlease create a 'data' folder next to the executable and add CSV files.")
    
    csv_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith('.csv')]
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in: {INPUT_FOLDER}")
    
    for f in csv_files:
        path = os.path.join(INPUT_FOLDER, f)
        df = pd.read_csv(path, encoding='utf-8', on_bad_lines='skip')
        
        if 'cards_' in f:
            files['cards'] = df
        elif 'OR_report' in f:
            files['or_report'] = df
        elif 'Weight_report' in f:
            files['weight_report'] = df
        elif 'StatAttackjockey' in f:
            files['jockey'] = df
        elif 'StatAttackTrainer' in f:
            files['trainer'] = df
        elif 'StatAttackExtra' in f:
            files['extra'] = df
        elif 'StatAttackStallion' in f:
            files['stallion'] = df
    
    required = ['cards', 'or_report', 'weight_report', 'jockey', 'trainer', 'extra']
    missing = [r for r in required if r not in files]
    if missing:
        raise FileNotFoundError(f"Missing required CSV files: {', '.join(missing)}\nFound files: {', '.join(files.keys())}")
    
    return files

def standardize_and_sync(files):
    for key in files:
        if 'horse_name' in files[key].columns:
            files[key].rename(columns={'horse_name': 'Horse'}, inplace=True)
        if 'track' in files[key].columns and 'Track' not in files[key].columns:
            files[key].rename(columns={'track': 'Track'}, inplace=True)
    
    horse_sets = []
    for key in ['cards', 'or_report', 'weight_report', 'jockey', 'trainer', 'extra']:
        if key in files and 'Horse' in files[key].columns:
            horses = set(files[key]['Horse'].dropna().str.strip())
            horse_sets.append(horses)
    
    common_horses = set.intersection(*horse_sets) if horse_sets else set()
    print(f"Found {len(common_horses)} common horses")
    
    for key in files:
        if 'Horse' not in files[key].columns:
            continue
        files[key] = files[key][files[key]['Horse'].isin(common_horses)]
        
        sort_cols = []
        if 'Track' in files[key].columns:
            sort_cols.append('Track')
        if 'RaceTime' in files[key].columns:
            sort_cols.append('RaceTime')
        sort_cols.append('Horse')
        files[key] = files[key].sort_values(sort_cols).reset_index(drop=True)
    
    return files

def merge_all_data(files):
    df = files['cards'].copy()
    
    if 'or_report' in files:
        or_df = files['or_report'][['Horse', 'Track', 'time', 'todayor', 'highchasewinor', 'highhurdlewinor']].copy()
        or_df.rename(columns={'time': 'RaceTime'}, inplace=True)
        df = df.merge(or_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    if 'weight_report' in files:
        wt_df = files['weight_report'][['Horse', 'Track', 'time', 'todayweight', 'maxwinningweight']].copy()
        wt_df.rename(columns={'time': 'RaceTime', 'maxwinningweight': 'highwinWGT'}, inplace=True)
        df = df.merge(wt_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    if 'jockey' in files:
        jk_df = files['jockey'][['Horse', 'Track', 'RaceTime', 'jockey14strike', 'jockey30strike', 'jockcsrstrike', 'jocktrainstrike']].copy()
        df = df.merge(jk_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    if 'trainer' in files:
        tr_df = files['trainer'][['Horse', 'Track', 'RaceTime', 'trainer14strike', 'trainer30strike', 'traincsrstrike']].copy()
        df = df.merge(tr_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    if 'extra' in files:
        ex_df = files['extra'][['Horse', 'Track', 'RaceTime', 'Track_Wins', 'Track_Places', 'Distance_Wins', 'Distance_Places', 'Class_Wins', 'Class_Places', 'Going_Wins', 'Going_Places']].copy()
        df = df.merge(ex_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    if 'stallion' in files:
        st_df = files['stallion'][['Horse', 'Track', 'RaceTime', 'stallion', 'stallionstrike', 'stallionagestrike', 
                                    'stalliondistancestrike', 'stalliontrackstrike', 'stalliongoingstrike', 'stallionclassstrike']].copy()
        df = df.merge(st_df, on=['Horse', 'RaceTime', 'Track'], how='left')
    
    return df

def calculate_raw_score(df):
    df['Raw Score'] = 0
    
    # Age (3-6 years = 1pt)
    if 'HorseAge' in df.columns:
        df['Raw Score'] += df['HorseAge'].apply(lambda x: 1 if pd.notna(x) and 3 <= x <= 6 else 0)
    
    # Track wins (>=1 = 2pts)
    if 'Track_Wins' in df.columns:
        df['Raw Score'] += df['Track_Wins'].apply(lambda x: 2 if pd.notna(x) and x >= 1 else 0)
    
    # Distance wins (>=1 = 2pts)
    if 'Distance_Wins' in df.columns:
        df['Raw Score'] += df['Distance_Wins'].apply(lambda x: 2 if pd.notna(x) and x >= 1 else 0)
    
    # Class wins (>=1 = 1pt)
    if 'Class_Wins' in df.columns:
        df['Raw Score'] += df['Class_Wins'].apply(lambda x: 1 if pd.notna(x) and x >= 1 else 0)
    
    # Going wins (>=1 = 2pts)
    if 'Going_Wins' in df.columns:
        df['Raw Score'] += df['Going_Wins'].apply(lambda x: 2 if pd.notna(x) and x >= 1 else 0)
    
    # Won at OR (>=1 = 2pts) - placeholder for now
    df['Raw Score'] += 0  # TODO: needs historical data
    
    # Won at Weight (>=1 = 2pts) - placeholder for now
    df['Raw Score'] += 0  # TODO: needs historical data
    
    # Trainer course strike rate
    if 'traincsrstrike' in df.columns:
        df['Raw Score'] += df['traincsrstrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                       else (2 if pd.notna(x) and x >= 10 
                                                       else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Trainer 14-day strike rate
    if 'trainer14strike' in df.columns:
        df['Raw Score'] += df['trainer14strike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                        else (2 if pd.notna(x) and x >= 10 
                                                        else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Trainer 30-day strike rate
    if 'trainer30strike' in df.columns:
        df['Raw Score'] += df['trainer30strike'].apply(lambda x: 2 if pd.notna(x) and x >= 20 
                                                        else (1 if pd.notna(x) and x >= 10 
                                                        else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Jockey 14-day strike rate
    if 'jockey14strike' in df.columns:
        df['Raw Score'] += df['jockey14strike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                       else (2 if pd.notna(x) and x >= 10 
                                                       else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Jockey 30-day strike rate
    if 'jockey30strike' in df.columns:
        df['Raw Score'] += df['jockey30strike'].apply(lambda x: 2 if pd.notna(x) and x >= 20 
                                                       else (1 if pd.notna(x) and x >= 10 
                                                       else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Jockey course strike rate
    if 'jockcsrstrike' in df.columns:
        df['Raw Score'] += df['jockcsrstrike'].apply(lambda x: 2 if pd.notna(x) and x >= 20 
                                                      else (1 if pd.notna(x) and x >= 10 
                                                      else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # Jockey-Trainer combo strike rate (different thresholds!)
    if 'jocktrainstrike' in df.columns:
        df['Raw Score'] += df['jocktrainstrike'].apply(lambda x: 2 if pd.notna(x) and x >= 25 
                                                        else (1 if pd.notna(x) and x >= 15 
                                                        else (-1 if pd.notna(x) and x < 5 else 0)))
    
    return df

def calculate_or_vs_weight(df):
    """Calculate OR vs Weight score by comparing horses in the same race with same weight"""
    df['OR vs Weight'] = 0
    
    if 'OfficialRating' not in df.columns or 'Weight_Pounds' not in df.columns:
        return df
    
    for (track, race_time), group in df.groupby(['Track', 'RaceTime']):
        for idx in group.index:
            horse_or = df.loc[idx, 'OfficialRating']
            horse_wt = df.loc[idx, 'Weight_Pounds']
            
            if pd.isna(horse_or) or pd.isna(horse_wt):
                continue
            
            same_weight_rivals = group[(group['Weight_Pounds'] == horse_wt) & (group.index != idx)]
            
            if len(same_weight_rivals) > 0:
                max_rival_or = same_weight_rivals['OfficialRating'].max()
                or_advantage = horse_or - max_rival_or
                
                if or_advantage >= 10:
                    df.loc[idx, 'OR vs Weight'] = 3
                elif or_advantage >= 5:
                    df.loc[idx, 'OR vs Weight'] = 2
                elif or_advantage >= 1:
                    df.loc[idx, 'OR vs Weight'] = 1
    
    return df

def calculate_breeding_score(df):
    df['Breeding'] = 0
    
    # SS - Stallion overall strike rate
    if 'stallionstrike' in df.columns:
        df['Breeding'] += df['stallionstrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                      else (2 if pd.notna(x) and x >= 10 
                                                      else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # SAgeS - Stallion age strike rate
    if 'stallionagestrike' in df.columns:
        df['Breeding'] += df['stallionagestrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                        else (2 if pd.notna(x) and x >= 10 
                                                        else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # SDistS - Stallion distance strike rate
    if 'stalliondistancestrike' in df.columns:
        df['Breeding'] += df['stalliondistancestrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                              else (2 if pd.notna(x) and x >= 10 
                                                              else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # STrackS - Stallion track strike rate
    if 'stalliontrackstrike' in df.columns:
        df['Breeding'] += df['stalliontrackstrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                          else (2 if pd.notna(x) and x >= 10 
                                                          else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # SGoingS - Stallion going strike rate
    if 'stalliongoingstrike' in df.columns:
        df['Breeding'] += df['stalliongoingstrike'].apply(lambda x: 3 if pd.notna(x) and x >= 20 
                                                          else (2 if pd.notna(x) and x >= 10 
                                                          else (-1 if pd.notna(x) and x < 5 else 0)))
    
    # SClassS - Stallion class strike rate (different thresholds!)
    if 'stallionclassstrike' in df.columns:
        df['Breeding'] += df['stallionclassstrike'].apply(lambda x: 3 if pd.notna(x) and x >= 25 
                                                          else (2 if pd.notna(x) and x >= 15 
                                                          else (-1 if pd.notna(x) and x < 5 else 0)))
    
    return df

def create_daily_runners(df):
    output = pd.DataFrame()
    
    output['RaceTime'] = df['RaceTime']
    output['Track'] = df['Track']
    output['Horse'] = df['Horse']
    output['Stallion'] = df.get('stallion', '')
    output['Jockey'] = df.get('Jockey', '')
    output['Trainer'] = df.get('Trainer', '')
    output['Owner'] = df.get('Owner', '')
    output['Odds'] = df.get('Odds', '')
    output['Class'] = df.get('Class', '')
    output['WGT (Lbs)'] = df.get('Weight_Pounds', '')
    output['highwinWGT'] = df.get('highwinWGT', 0)
    output['OR'] = df.get('OfficialRating', '')
    output['highwinOR'] = df.get('highchasewinor', df.get('highhurdlewinor', 0))
    output['Stall'] = df.get('Stall', 0)
    output['Age'] = df.get('HorseAge', '')
    output['Track_Wins'] = df.get('Track_Wins', 0)
    output['Dist Wins'] = df.get('Distance_Wins', 0)
    output['Class Wins'] = df.get('Class_Wins', 0)
    output['Going Wins'] = df.get('Going_Wins', 0)
    output['Won at OR'] = 0
    output['Won at Weight'] = 0
    output['traincsrstrike'] = df.get('traincsrstrike', '')
    output['trainer14strike'] = df.get('trainer14strike', '')
    output['trainer30strike'] = df.get('trainer30strike', '')
    output['jockey14strike'] = df.get('jockey14strike', '')
    output['jockey30trike'] = df.get('jockey30strike', '')
    output['jockcsrstrike'] = df.get('jockcsrstrike', '')
    output['jocktrainstrike'] = df.get('jocktrainstrike', '')
    output['OR vs Weight'] = df.get('OR vs Weight', 0)
    output['Draw Advantage'] = ''
    output['Raw Score'] = df.get('Raw Score', 0)
    output['Breeding'] = df.get('Breeding', 0)
    output['Total Score'] = df.get('Raw Score', 0) + df.get('Breeding', 0)
    output['SS'] = df.get('stallionstrike', '')
    output['SAgeS'] = df.get('stallionagestrike', '')
    output['SDistS'] = df.get('stalliondistancestrike', '')
    output['STrackS'] = df.get('stalliontrackstrike', '')
    output['SGoingS'] = df.get('stalliongoingstrike', '')
    output['SClassS'] = df.get('stallionclassstrike', '')
    output['Comments'] = ''
    
    return output

def main():
    try:
        print("Loading CSV files...")
        files = load_csv_files()
        print(f"Loaded {len(files)} files: {list(files.keys())}")
        
        print("\nStandardizing and syncing horses...")
        files = standardize_and_sync(files)
        
        print("\nMerging all data...")
        df = merge_all_data(files)
        print(f"Merged data: {len(df)} rows")
        
        print("\nCalculating scores...")
        df = calculate_raw_score(df)
        df = calculate_or_vs_weight(df)
        df = calculate_breeding_score(df)
        
        print("\nCreating Daily Runners output...")
        df_daily = create_daily_runners(df)
        
        print("\nExporting to Excel...")
        with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
            df_daily.to_excel(writer, sheet_name='Daily Runners', index=False)
            
            for key, data in files.items():
                sheet_name = key.replace('_', ' ').title()
                data.to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"\nComplete! Output saved to: {OUTPUT_FILE}")
        print(f"Total horses: {len(df_daily)}")
        print(f"Average Raw Score: {df_daily['Raw Score'].mean():.2f}")
        print(f"Average Breeding Score: {df_daily['Breeding'].mean():.2f}")
        print(f"Average Total Score: {df_daily['Total Score'].mean():.2f}")
        
        os.startfile(OUTPUT_FILE)
    except Exception as e:
        import traceback
        error_msg = f"ERROR: {str(e)}\n\nDetails:\n{traceback.format_exc()}"
        print(error_msg)
        with open(os.path.join(SCRIPT_DIR, 'error_log.txt'), 'w') as f:
            f.write(error_msg)
        input("\nPress Enter to exit...")

if __name__ == '__main__':
    main()
