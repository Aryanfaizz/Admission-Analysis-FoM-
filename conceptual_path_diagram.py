"""
Conceptual Path Diagram - Clean & Simple Version
Dalhousie Faculty of Medicine
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

# Create clean figure
fig, ax = plt.subplots(figsize=(16, 10), facecolor='white')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis('off')

# Professional colors
BLUE = '#1e40af'
ORANGE = '#ea580c'
GREEN = '#047857'
PURPLE = '#7c3aed'
GRAY = '#64748b'

# ================== TITLE ==================
ax.text(5, 9.5, 'Admissions → Training → Licensure', 
        fontsize=26, fontweight='bold', ha='center', color=BLUE)
ax.text(5, 9, 'Predictive Validity Framework  •  Dalhousie Medicine (2020-2029)', 
        fontsize=13, ha='center', color=GRAY, style='italic')

# ================== LEVEL 1: ADMISSIONS ==================
# Academic box
box1 = FancyBboxPatch((0.3, 6.5), 2.8, 1.8, boxstyle="round,pad=0.15",
                      edgecolor=BLUE, facecolor=BLUE, alpha=0.1, linewidth=3)
ax.add_patch(box1)
ax.text(1.7, 7.8, 'Admissions Variables', fontsize=14, ha='center',fontweight='bold', color=BLUE)
ax.text(1.7, 7.3, '• GPA, MCAT, MMI', fontsize=11, ha='center', color=GRAY)
ax.text(1.7, 6.9, '• CASPer, Composites', fontsize=11, ha='center', color=GRAY)

# ================== LEVEL 2: MEDIATOR (EMPHASIZED) ==================
# Large mediator box
mediator = FancyBboxPatch((3.5, 5.5), 3, 3, boxstyle="round,pad=0.2",
                         edgecolor=ORANGE, facecolor='#fff7ed', alpha=0.9, 
                         linewidth=4, linestyle='--')
ax.add_patch(mediator)

ax.text(5, 8, 'MEDIATOR', fontsize=10, ha='center', fontweight='bold',
        color='white', bbox=dict(boxstyle='round,pad=0.4', facecolor=ORANGE, edgecolor=ORANGE))

ax.text(5, 7.4, 'Early Academic Performance', fontsize=15, ha='center', 
        fontweight='bold', color=ORANGE)
ax.text(5, 6.9, 'Med 1 & Med 2 Averages', fontsize=12, ha='center', 
        color=GRAY, style='italic')

# Key finding
ax.text(5, 6.2, 'r > 0.70 inter-correlation', fontsize=10, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#d1fae5', edgecolor=GREEN, linewidth=2),
        color=GREEN, fontweight='bold')

# ================== LEVEL 3: OUTCOMES ==================
# Licensure box (ultimate outcome)
box3 = FancyBboxPatch((7.2, 6.5), 2.5, 1.8, boxstyle="round,pad=0.15",
                      edgecolor=PURPLE, facecolor=PURPLE, alpha=0.1, linewidth=3)
ax.add_patch(box3)
ax.text(8.45, 7.8, 'Licensure Success', fontsize=14, ha='center', fontweight='bold', color=PURPLE)
ax.text(8.45, 7.3, 'MCCQE Part I', fontsize=11, ha='center', color=GRAY)
ax.text(8.45, 6.9, '(Ultimate Outcome)', fontsize=10, ha='center', color=GRAY, style='italic')

# ================== ARROWS ==================

# Arrow 1: Admissions → Early Performance
arrow1 = FancyArrowPatch((3.1, 7.4), (3.5, 7.4),
                        arrowstyle='->,head_width=0.5,head_length=0.5',
                        linewidth=4, color=BLUE, alpha=0.8, zorder=5)
ax.add_patch(arrow1)
ax.text(3.3, 7.8, 'r = 0.40-0.50', fontsize=10, ha='center', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=BLUE, linewidth=2))

# Arrow 2: Early → Licensure (PRIMARY PATH)
arrow2 = FancyArrowPatch((6.5, 7.4), (7.2, 7.4),
                        arrowstyle='->,head_width=0.6,head_length=0.6',
                        linewidth=6, color=ORANGE, alpha=0.9, zorder=5)
ax.add_patch(arrow2)
ax.text(6.85, 7.9, '★ PRIMARY PATH ★', fontsize=11, ha='center', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#fef3c7', edgecolor=ORANGE, linewidth=3),
        color='#92400e')
ax.text(6.85, 6.9, 'r = 0.55-0.65', fontsize=10, ha='center', fontweight='bold', color=ORANGE)

# Arrow 3: Direct path (attenuated - shown weak)
arrow3 = FancyArrowPatch((3.1, 6.9), (7.2, 6.9),
                        arrowstyle='->,head_width=0.3,head_length=0.3',
                        linewidth=2, color=GRAY, alpha=0.3, linestyle=':', zorder=3,
                        connectionstyle="arc3,rad=-.3")
ax.add_patch(arrow3)
ax.text(5, 5.8, 'Direct effect (weak after mediation)', fontsize=9, ha='center',
        style='italic', color=GRAY, alpha=0.7)

# ================== ADDITIONAL OUTCOMES (simplified) ==================
# Med 3/4 box
box4 = FancyBboxPatch((4, 3.5), 2, 1.2, boxstyle="round,pad=0.1",
                      edgecolor=GREEN, facecolor=GREEN, alpha=0.08, linewidth=2)
ax.add_patch(box4)
ax.text(5, 4.4, 'Advanced Training', fontsize=11, ha='center', fontweight='bold', color=GREEN)
ax.text(5, 3.9, 'Med 3 & 4, Clerkship', fontsize=9, ha='center', color=GRAY)

# Arrow from Early to Med 3/4
arrow4 = FancyArrowPatch((5, 5.5), (5, 4.7),
                        arrowstyle='->,head_width=0.4,head_length=0.4',
                        linewidth=3, color=GREEN, alpha=0.7)
ax.add_patch(arrow4)

# ================== KEY FINDINGS BOX ==================
findings_box = FancyBboxPatch((0.3, 0.3), 9.4, 2.5, boxstyle="round,pad=0.15",
                             edgecolor=GRAY, facecolor='#f8fafc', alpha=0.95, linewidth=2)
ax.add_patch(findings_box)

ax.text(5, 2.5, 'Phase 1 Key Findings', fontsize=14, ha='center', fontweight='bold', color=BLUE)

# Three columns of findings
col1 = 2
col2 = 5
col3 = 8
y_pos = 1.8

ax.text(col1, y_pos, '📊 Predictive Validity', fontsize=11, ha='center', fontweight='bold', color=BLUE)
ax.text(col1, y_pos-0.4, 'Academic: r = 0.45', fontsize=9, ha='center', color=GRAY)
ax.text(col1, y_pos-0.7, 'Non-academic: r = 0.18', fontsize=9, ha='center', color=GRAY)
ax.text(col1, y_pos-1, 'Academic > Non-academic', fontsize=9, ha='center', color=GREEN, fontweight='bold')

ax.text(col2, y_pos, '🎯 Mediation Effect', fontsize=11, ha='center', fontweight='bold', color=ORANGE)
ax.text(col2, y_pos-0.4, 'Med 1-2 primary predictor', fontsize=9, ha='center', color=GRAY)
ax.text(col2, y_pos-0.7, 'of licensure outcomes', fontsize=9, ha='center', color=GRAY)
ax.text(col2, y_pos-1, 'Training adds value', fontsize=9, ha='center', color=GREEN, fontweight='bold')

ax.text(col3, y_pos, '⚖️ Program Stability', fontsize=11, ha='center', fontweight='bold', color=PURPLE)
ax.text(col3, y_pos-0.4, 'ICC = 0.17 (low)', fontsize=9, ha='center', color=GRAY)
ax.text(col3, y_pos-0.7, '83% individual variance', fontsize=9, ha='center', color=GRAY)
ax.text(col3, y_pos-1, 'Consistent quality', fontsize=9, ha='center', color=GREEN, fontweight='bold')

# ================== FOOTER ==================
ax.text(5, 0.1, 'Dalhousie Faculty of Medicine  |  Assessment & Evaluation Unit  |  February 2026', 
        fontsize=9, ha='center', color=GRAY)

# Save
plt.tight_layout()
plt.savefig('conceptual_path_diagram.png', dpi=300, bbox_inches='tight', 
           facecolor='white', pad_inches=0.2)
print("\n✓ Clean conceptual path diagram created!")
print("  • Simple, uncluttered design")
print("  • Clear visual hierarchy") 
print("  • Emphasis on key mediation pathway")
print("  • 300 DPI publication quality\n")
plt.close()
