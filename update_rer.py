import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SEASON = 2026
url = f'https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{SEASON}.csv'
df = pd.read_csv(url)
wr = df[(df['position'] == 'WR') & (df['season_type'] == 'REG')].copy()
week = int(wr['week'].max())
cols = ['targets', 'receptions', 'receiving_yards', 'receiving_yards_after_catch', 'receiving_first_downs', 'receiving_tds']
s = wr.groupby('player_name')[cols].sum().reset_index()
min_targets = max(15, week * 6)
s = s[(s.targets >= min_targets) & (s.receptions > 0)].copy()
if s.empty:
    raise ValueError('No qualifying receivers found')
metrics = {
    'yards_per_target': (s.receiving_yards / s.targets, .25),
    'yac_per_reception': (s.receiving_yards_after_catch / s.receptions, .25),
    'catch_rate': (s.receptions / s.targets, .15),
    'yards_per_reception': (s.receiving_yards / s.receptions, .15),
    'first_downs_per_target': (s.receiving_first_downs / s.targets, .10),
    'tds_per_reception': (s.receiving_tds / s.receptions, .10),
}
s['RER'] = sum(values.rank(pct=True) * 100 * weight for values, weight in metrics.values())
teams = wr.sort_values('week').drop_duplicates('player_name', keep='last').set_index('player_name')['team']
s['team'] = s.player_name.map(teams)
visual_df = s.sort_values('RER', ascending=False).head(15)[['player_name','team','targets','receptions','receiving_yards','receiving_tds','RER']].reset_index(drop=True)
visual_df.columns = ['PLAYER','TEAM','TGT','REC','YDS','TD','RER']
visual_df.insert(0, 'RK', range(1, len(visual_df)+1))
visual_df['RER'] = visual_df['RER'].map('{:.2f}'.format)
visual_df.to_csv('rer_leaderboard.csv', index=False)

navy, green = '#091629', '#39FF14'
fig, ax = plt.subplots(figsize=(11, 13), facecolor=navy)
ax.axis('off')
table = ax.table(cellText=visual_df.values, colLabels=visual_df.columns, cellLoc='center', colWidths=[.06,.26,.10,.10,.10,.13,.09,.16], bbox=[0,0,1,1])
table.auto_set_font_size(False)
table.set_fontsize(14)
for (r,c), cell in table.get_celld().items():
    cell.set_edgecolor(navy)
    cell.set_linewidth(3)
    cell.set_facecolor('#233752' if r == 0 else '#152740' if r % 2 else '#0D1C31')
    cell.set_text_props(color=green if c == 7 else 'white', weight='bold' if r == 0 or c == 7 else 'normal')
    if c == 1:
        cell.get_text().set_ha('left')
fig.text(.05,.95,'ANALYTICS BY BRYCE',color=green,fontsize=15,weight='bold')
fig.text(.05,.90,'Receiver Efficiency Rating',color='white',fontsize=28,weight='bold')
fig.text(.05,.865,f'{SEASON} NFL SEASON | THROUGH WEEK {week} | TOP {len(visual_df)}',color='#94A3B8',fontsize=12)
fig.text(.05,.09,'Six weighted statistical categories. Minimum qualification: 6 targets per NFL week, with a minimum of 15 total targets.',color='white')
fig.text(.05,.045,'SOURCE: NFLVERSE',color='#94A3B8')
fig.text(.95,.045,'BEYOND THE BOX SCORE',color=green,ha='right',weight='bold')
plt.subplots_adjust(left=.05,right=.95,top=.83,bottom=.13)
fig.savefig('RER_Top15.png',dpi=300,facecolor=navy)
plt.close(fig)
print(f'Updated RER through week {week}: {len(s)} qualifying receivers')
