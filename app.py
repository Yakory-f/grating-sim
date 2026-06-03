"""
Green Laser Grating Diffraction Simulation — Streamlit Web App
==============================================================
Fraunhofer diffraction for a 1D multi-slit grating.
Computes the intensity distribution and renders a 2D screen-like pattern.

Physics:
    I(θ) = I₀ · [sin(α)/α]² · [sin(Nβ)/sin(β)]²
    where  α = π·a·sinθ / λ   (single-slit diffraction factor)
           β = π·d·sinθ / λ   (multi-slit interference factor)

Usage:
    pip install streamlit numpy matplotlib
    streamlit run app.py
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# ============================================================
# Default parameters — edit here to change initial values
# ============================================================
WAVELENGTH = 532              # Green laser wavelength (nm), fixed
DEFAULT_D = 4.0               # Grating constant d (μm), center-to-center slit spacing
DEFAULT_A = 1.0               # Slit width a (μm)
DEFAULT_N = 5                 # Number of slits N
X_RANGE = 1.0                 # Display range ±sinθ (full visible range)
# ============================================================

# ---- Page config ----
st.set_page_config(page_title="Grating Diffraction", layout="wide")
st.title("Green Laser Grating Diffraction Simulation")

# ---- Sidebar: parameter sliders ----
st.sidebar.header("Parameters")

d_slider = st.sidebar.slider(
    "Grating constant d (μm)",
    min_value=1.0, max_value=20.0, value=DEFAULT_D, step=0.1,
    help="Center-to-center spacing between adjacent slits. Smaller d → orders spread farther apart."
)

a_slider = st.sidebar.slider(
    "Slit width a (μm)",
    min_value=0.1, max_value=10.0, value=DEFAULT_A, step=0.1,
    help="Width of each individual slit. Smaller a → broader single-slit envelope. Must be ≤ d."
)

N = st.sidebar.slider(
    "Number of slits N",
    min_value=2, max_value=50, value=DEFAULT_N, step=1,
    help="Total number of slits. Larger N → sharper principal maxima, more secondary maxima."
)

# ---- Unit conversion (μm → m, nm → m) ----
lam = WAVELENGTH * 1e-9
d = d_slider * 1e-6
a_raw = a_slider * 1e-6
if a_raw > d:
    a = d  # Physical constraint: slit width cannot exceed spacing
    st.sidebar.caption(f"a capped at d = {d_slider:.1f} μm (a cannot exceed d)")
else:
    a = a_raw

# ============================================================
# Core computation: diffraction intensity distribution
# ============================================================
# Use sinθ as the independent variable (proportional to screen position)
sin_theta = np.linspace(-X_RANGE, X_RANGE, 20000)

# α = (π·a / λ) · sinθ  — half phase difference from single-slit diffraction
# β = (π·d / λ) · sinθ  — half phase difference from adjacent-slit interference
alpha = np.pi * a * sin_theta / lam
beta  = np.pi * d * sin_theta / lam

# Single-slit diffraction factor sinc²(α): modulates relative intensity of each order
with np.errstate(divide='ignore', invalid='ignore'):
    envelope = (np.sin(alpha) / alpha) ** 2
    envelope[alpha == 0] = 1.0

# Multi-slit interference factor [sin(Nβ)/sin(β)]²: determines positions and sharpness
with np.errstate(divide='ignore', invalid='ignore'):
    interference = (np.sin(N * beta) / np.sin(beta)) ** 2
    interference[beta == 0] = N ** 2

# Total intensity = interference × diffraction envelope (normalized)
intensity = envelope * interference
intensity /= np.max(intensity)
envelope_norm = envelope / np.max(envelope)

# ============================================================
# Locate principal maxima and identify missing orders
# ============================================================
# Principal maxima at d·sinθ = mλ  →  sinθ = m·λ/d
max_order = int(d / lam)  # highest visible order within |sinθ| ≤ 1

principal_maxima = []
for m in range(-max_order, max_order + 1):
    st_m = m * lam / d                     # sinθ for the m-th order
    if abs(st_m) > X_RANGE:
        continue

    idx = np.argmin(np.abs(sin_theta - st_m))
    I_val = intensity[idx]

    # Missing order: principal maximum coincides with a single-slit minimum
    # Single-slit zeros: a·sinθ = k·λ, k = ±1, ±2, ...
    k_ratio = a * st_m / lam
    is_missing = (abs(k_ratio - round(k_ratio)) < 0.001
                  and abs(round(k_ratio)) > 0)

    principal_maxima.append({
        'm': m, 'pos': st_m, 'intensity': I_val, 'missing': is_missing
    })

# ============================================================
# Fig. 1: 1D diffraction intensity distribution
# ============================================================
fig1, ax1 = plt.subplots(figsize=(10, 5))

# Main intensity curve (green)
ax1.plot(sin_theta, intensity, color='#00BB00', linewidth=1.2,
         label='Diffraction intensity I(θ)')
# Single-slit envelope (red dashed)
ax1.plot(sin_theta, envelope_norm, color='red', linewidth=0.8,
         linestyle='--', alpha=0.55, label='Single-slit envelope')

# Vertical lines at envelope zeros (clarify missing-order origin)
for k in range(1, 30):
    zero_pos = k * lam / a
    if abs(zero_pos) < X_RANGE:
        ax1.axvline(zero_pos, color='gray', linewidth=0.3,
                    linestyle=':', alpha=0.35)
        ax1.axvline(-zero_pos, color='gray', linewidth=0.3,
                    linestyle=':', alpha=0.35)

# Annotate each principal maximum
for pm in principal_maxima:
    if pm['missing']:
        # Missing order: gray cross marker + label
        ax1.plot(pm['pos'], 0.02, 'x', color='gray', markersize=9,
                 markeredgewidth=1.5)
        ax1.annotate(f"m={pm['m']}\n(missing)",
                     xy=(pm['pos'], 0.05), fontsize=7.5, color='gray',
                     ha='center', va='bottom')
    else:
        # Normal order: blue dot + order label
        ax1.plot(pm['pos'], pm['intensity'], 'o', color='#0066FF',
                 markersize=5, zorder=5)
        ax1.annotate(f"m={pm['m']}",
                     xy=(pm['pos'], pm['intensity'] + 0.03),
                     fontsize=8, color='#0066FF', ha='center', va='bottom',
                     fontweight='bold')

ax1.set_xlabel('sinθ', fontsize=13)
ax1.set_ylabel('Relative Intensity I / I₀', fontsize=13)
ax1.set_title('Fig. 1: 1D Diffraction Intensity Distribution', fontsize=15, fontweight='bold')
ax1.set_xlim(-X_RANGE, X_RANGE)
ax1.set_ylim(-0.03, 1.08)
ax1.legend(loc='upper right', fontsize=10, framealpha=0.8)
ax1.grid(True, alpha=0.25)
ax1.tick_params(labelsize=10)

fig1.tight_layout()

# ============================================================
# Fig. 2: 2D diffraction pattern (simulated screen view)
# ============================================================
fig2, ax2 = plt.subplots(figsize=(10, 6))

display_range = X_RANGE  # full visible range
mask = np.abs(sin_theta) <= display_range
sin_theta_vis = sin_theta[mask]
intensity_vis = intensity[mask]

# Vertical direction: Gaussian laser beam profile
n_y = 800
y_vals = np.linspace(-1, 1, n_y)
y_gauss = np.exp(-(y_vals / 0.35) ** 2)

# Build 2D image
pattern_2d = intensity_vis[np.newaxis, :] * y_gauss[:, np.newaxis]

# Gamma correction: simulates nonlinear brightness response of human eye / screen
pattern_display = pattern_2d ** 0.45

# Custom green-laser colormap: black → deep green → bright green → white-green
green_colors = [
    (0.00, 0.00, 0.00),   # pure black (background)
    (0.00, 0.06, 0.00),   # very dark green
    (0.00, 0.20, 0.00),   # mid green
    (0.00, 0.50, 0.00),   # bright green
    (0.15, 0.80, 0.00),   # yellow-green
    (0.55, 1.00, 0.35),   # white-green (saturated center)
]
green_cmap = LinearSegmentedColormap.from_list(
    'laser_green', green_colors, N=512
)

ax2.imshow(pattern_display, aspect='auto', cmap=green_cmap,
           extent=[-display_range, display_range, -1, 1],
           origin='lower', interpolation='bilinear')

# Mark missing orders on the 2D pattern
for pm in principal_maxima:
    if pm['missing'] and abs(pm['pos']) < display_range:
        ax2.axvline(pm['pos'], color='gray', linewidth=0.5,
                    linestyle='--', alpha=0.5)
        ax2.annotate(f"missing m={pm['m']}", xy=(pm['pos'], -0.92),
                     fontsize=6.5, color='gray', ha='center', va='top',
                     rotation=90)

ax2.set_xlabel('sinθ', fontsize=13)
ax2.set_ylabel('Vertical position', fontsize=13)
ax2.set_title('Fig. 2: 2D Diffraction Pattern (Screen View)', fontsize=15, fontweight='bold')
ax2.tick_params(labelsize=10)

fig2.tight_layout()

# ============================================================
# Render: two figures side by side
# ============================================================
col_left, col_right = st.columns(2)

with col_left:
    st.pyplot(fig1)

with col_right:
    st.pyplot(fig2)
