import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SEASON = 2026
url = f'https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{SEASON}.csv'
df = pd.read_csv(url)
rb = df[(df.position == 'RB') & (df.season_type == 'REG')].copy()
week = int(rb.week.max())
cols = ['carries','rushing_yards','rushing_first_downs','rushing_tds','rushing_10','receptions','receiving_yards','receiving_tds']
s = rb.groupby('player_display_name')[cols].sum().reset_index()
min_carries = max(15, week * 6)
s = s[s.carries >= min_carries].copy()
metrics = {
    'yards_per_carry': (s.rushing_yards / s.carries, .30),
    'explosive_run_rate': (s.rushing_10 / s.carries, .25),
    'first_downs_per_carry': (s.rushing_first_downs / s.carries, .15),
    'yards_per_reception': (s.receiving_yards / s.receptions.where(s.receptions > 0), .15),
    'touchdowns_per_carry': (s.rushing_tds / s.carries, .15),
}
for name, (values, weight) in metrics.items():
    s[name] = values
    s[name + '_score'] = values.rank(pct=True) * 100
s['RBER'] = sum(s[name + '_score'] * weight for name, (_, weight) in metrics.items())
teams = rb.sort_values('week').drop_duplicates('player_display_name', keep='last').set_index('player_display_name')['team']
s['team'] = s.player_display_name.map(teams)
s = s.dropna(subset=['RBER']).sort_values('RBER', ascending=False)
if s.empty:
    raise ValueError('No running backs with a valid RBER score')
visual_df = s.head(15)[['player_display_name','team','carries','rushing_yards','yards_per_carry','rushing_tds','RBER']].reset_index(drop=True)
visual_df.columns = ['PLAYER','TEAM','CAR','YDS','YPC','TD','RBER']
visual_df.insert(0,'RK',range(1,len(visual_df)+1))
for col in ['YPC','RBER']:
    visual_df[col] = visual_df[col].map('{:.2f}'.format)
visual_df.to_csv('rber_leaderboard.csv', index=False)

navy, green = '#091629', '#39FF14'
fig, ax = plt.subplots(figsize=(11,13), facecolor=navy)
ax.axis('off')
table = ax.table(cellText=visual_df.values, colLabels=visual_df.columns, cellLoc='center', colWidths=[.06,.30,.09,.09,.12,.10,.08,.16], bbox=[0,0,1,1])
table.auto_set_font_size(False)
table.set_fontsize(13)
for (r,c), cell in table.get_celld().items():
    cell.set_edgecolor(navy)
    cell.set_linewidth(3)
    cell.set_facecolor('#233752' if r == 0 else '#152740' if r % 2 else '#0D1C31')
    cell.set_text_props(color=green if c == 7 else 'white', weight='bold' if r == 0 or c == 7 else 'normal')
    if c == 1:
        cell.get_text().set_ha('left')
fig.text(.05,.95,'ANALYTICS BY BRYCE',color=green,fontsize=15,weight='bold')
fig.text(.05,.90,'Running Back Efficiency Rating',color='white',fontsize=28,weight='bold')
fig.text(.05,.865,f'{SEASON} NFL SEASON | THROUGH WEEK {week} | TOP {len(visual_df)}',color='#94A3B8',fontsize=12)
fig.text(.05,.09,f'Five weighted statistical categories. Minimum {min_carries} carries; valid receiving rate required.',color='white',fontsize=10)
fig.text(.05,.045,'SOURCE: NFLVERSE',color='#94A3B8')
fig.text(.95,.045,'BEYOND THE BOX SCORE',color=green,ha='right',weight='bold')
plt.subplots_adjust(left=.05,right=.95,top=.83,bottom=.13)
fig.savefig('RBER_Top15.png',dpi=300,facecolor=navy)
plt.close(fig)
print(f'Updated RBER through week {week}: {len(s)} scored running backs')
