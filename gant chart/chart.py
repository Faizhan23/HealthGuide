import matplotlib.pyplot as plt

tasks = [
    ("Final Submission & Finalizing", 11, 1, "#a61c1c"), 
    ("Report Writing", 8, 3, "#d99b26"),               
    ("Testing Phase (pytest + report)", 9, 1, "#38a169"), 
    ("Sprint 4: Progress & Settings", 7, 2, "#2b6cb0"),   
    ("Sprint 3: Dashboard & Engine", 5, 2, "#2b6cb0"),   
    ("Sprint 2: Logging Modules", 3, 2, "#2b6cb0"),       
    ("Sprint 1: Auth & Profile", 1, 2, "#2b6cb0"),       
    ("Phase 0: Planning & Setup", 0, 1, "#718096")       
]

fig, ax = plt.subplots(figsize=(10, 6))

names = [t[0] for t in tasks]
starts = [t[1] for t in tasks]
durations = [t[2] for t in tasks]
colors = [t[3] for t in tasks]

ax.barh(names, starts, color='none') 
bars = ax.barh(names, durations, left=starts, color=colors) 

for bar, duration in zip(bars, durations):
    width = bar.get_width()
    y_center = bar.get_y() + bar.get_height() / 2
    label = f"{duration} wk" if duration == 1 else f"{duration} wks"
    ax.text(bar.get_x() + width + 0.2, y_center, label, 
            va='center', ha='left', fontsize=9, color='#2d3748')

ax.set_xlim(0, 12)
ax.set_xticks(range(0, 13))
ax.set_xlabel("Project Week", fontsize=10, labelpad=8)
ax.set_title("HealthGuide project gantt chart (12 Week Timeline)", fontsize=12, fontweight='bold', pad=15)

ax.invert_yaxis()

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#cbd5e0')
ax.spines['bottom'].set_color('#cbd5e0')
ax.xaxis.grid(True, linestyle='--', alpha=0.5, color='#e2e8f0')
ax.set_axisbelow(True)

from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#718096', label='Planning & Setup'),
    Patch(facecolor='#2b6cb0', label='Sprint Development'),
    Patch(facecolor='#38a169', label='Testing'),
    Patch(facecolor='#d99b26', label='Report Writing'),
    Patch(facecolor='#a61c1c', label='Submission')
]
ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.15),
          ncol=5, frameon=False, fontsize=9)

plt.tight_layout()
plt.show()