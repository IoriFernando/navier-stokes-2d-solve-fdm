import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle, Circle, Polygon
import numpy as np

# Canvas dimensions in pixels
CANVAS_W, CANVAS_H = 1200, 760
DPI = 100
FIG_W, FIG_H = CANVAS_W / DPI, CANVAS_H / DPI  # 12.0 x 7.6 inches

# Periodic domain rectangle centered on canvas, aspect ratio 600:380
RECT_W, RECT_H = 600.0, 380.0
RECT_X0 = (CANVAS_W - RECT_W) / 2.0  # 300.0
RECT_Y0 = (CANVAS_H - RECT_H) / 2.0  # 190.0
RECT_X1 = RECT_X0 + RECT_W          # 900.0
RECT_Y1 = RECT_Y0 + RECT_H          # 570.0

# Colors
BG_COLOR = "#FFFFFF"
DOMAIN_FILL = "#F4F6F8"
BLUE_EDGE = "#1F77B4"
ORANGE_EDGE = "#FF7F0E"
PARTICLE_COLOR = "#1B2A41"

# Particle & trail parameters
PARTICLE_DIAM = 34.0
PARTICLE_R = PARTICLE_DIAM / 2.0
# 70% of rectangle height measured from the top:
# y_from_bottom = RECT_Y0 + (1.0 - 0.70) * RECT_H = RECT_Y0 + 0.30 * RECT_H
PARTICLE_Y = RECT_Y0 + 0.30 * RECT_H

# Animation parameters: 4 s at 30 fps -> 120 frames per cycle;
# frame 0 and frame N_FRAMES match so the loop is seamless.
FPS = 30
DURATION = 4.0
N_FRAMES = int(FPS * DURATION)  # 120 steps per full period (0..119, frame 120 == frame 0)

# Trail: 6 ghost circles spaced behind the particle along the periodic domain
N_GHOSTS = 6
GHOST_SPACING = 22.0  # px between consecutive trail circles
GHOST_ALPHAS = np.linspace(0.35, 0.05, N_GHOSTS)

plt.rcParams["path.simplify"] = False

fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
fig.patch.set_facecolor(BG_COLOR)
ax.set_facecolor(BG_COLOR)
ax.set_xlim(0, CANVAS_W)
ax.set_ylim(0, CANVAS_H)
ax.set_aspect("equal")
ax.axis("off")
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

# Domain rectangle fill (drawn first)
domain_rect = Rectangle(
    (RECT_X0, RECT_Y0),
    RECT_W,
    RECT_H,
    facecolor=DOMAIN_FILL,
    edgecolor="none",
    zorder=1,
    antialiased=True,
)
ax.add_patch(domain_rect)

# Clip path matching the periodic domain interior so periodic wrapping is cleanly clipped
clip_rect = Rectangle((RECT_X0, RECT_Y0), RECT_W, RECT_H, transform=ax.transData)

# Ghost trail circles (wrapped periodically across [RECT_X0, RECT_X1) and clipped)
ghost_patches = []
for alpha in GHOST_ALPHAS:
    c = Circle(
        (RECT_X0 + PARTICLE_R, PARTICLE_Y),
        radius=PARTICLE_R,
        facecolor=PARTICLE_COLOR,
        edgecolor="none",
        alpha=float(alpha),
        zorder=2,
        antialiased=True,
    )
    c.set_clip_path(clip_rect)
    ax.add_patch(c)
    ghost_patches.append(c)

# Main particle circle (clipped to periodic domain)
particle_patch = Circle(
    (RECT_X0 + PARTICLE_R, PARTICLE_Y),
    radius=PARTICLE_R,
    facecolor=PARTICLE_COLOR,
    edgecolor="none",
    zorder=3,
    antialiased=True,
)
particle_patch.set_clip_path(clip_rect)
ax.add_patch(particle_patch)

# Thick edges (8 px) drawn above particle/trail
# Left and right edges in #1F77B4
ax.plot(
    [RECT_X0, RECT_X0],
    [RECT_Y0, RECT_Y1],
    color=BLUE_EDGE,
    linewidth=8.0,
    solid_capstyle="butt",
    zorder=4,
    antialiased=True,
)
ax.plot(
    [RECT_X1, RECT_X1],
    [RECT_Y0, RECT_Y1],
    color=BLUE_EDGE,
    linewidth=8.0,
    solid_capstyle="butt",
    zorder=4,
    antialiased=True,
)

# Top and bottom edges in #FF7F0E
ax.plot(
    [RECT_X0, RECT_X1],
    [RECT_Y1, RECT_Y1],
    color=ORANGE_EDGE,
    linewidth=8.0,
    solid_capstyle="butt",
    zorder=4,
    antialiased=True,
)
ax.plot(
    [RECT_X0, RECT_X1],
    [RECT_Y0, RECT_Y0],
    color=ORANGE_EDGE,
    linewidth=8.0,
    solid_capstyle="butt",
    zorder=4,
    antialiased=True,
)

# Small filled upward triangle marker at midpoint of left and right edges (#1F77B4)
tri_w, tri_h = 10.0, 9.0
mid_y = 0.5 * (RECT_Y0 + RECT_Y1)
for edge_x in (RECT_X0, RECT_X1):
    up_tri = Polygon(
        [
            (edge_x - tri_w / 2.0, mid_y - tri_h / 2.0),
            (edge_x + tri_w / 2.0, mid_y - tri_h / 2.0),
            (edge_x, mid_y + tri_h / 2.0),
        ],
        closed=True,
        facecolor=BLUE_EDGE,
        edgecolor="none",
        zorder=5,
        antialiased=True,
    )
    ax.add_patch(up_tri)

# Two small right-pointing triangle markers side by side at midpoint of top and bottom edges (#FF7F0E)
rt_w, rt_h = 9.0, 10.0
rt_gap = 4.0
mid_x = 0.5 * (RECT_X0 + RECT_X1)
centers_x = [
    mid_x - (rt_w + rt_gap) / 2.0,
    mid_x + (rt_w + rt_gap) / 2.0,
]
for edge_y in (RECT_Y1, RECT_Y0):
    for cx in centers_x:
        right_tri = Polygon(
            [
                (cx - rt_w / 2.0, edge_y - rt_h / 2.0),
                (cx - rt_w / 2.0, edge_y + rt_h / 2.0),
                (cx + rt_w / 2.0, edge_y),
            ],
            closed=True,
            facecolor=ORANGE_EDGE,
            edgecolor="none",
            zorder=5,
            antialiased=True,
        )
        ax.add_patch(right_tri)


def wrap_x(x_val: float) -> float:
    return RECT_X0 + ((x_val - RECT_X0) % RECT_W)


def update(frame_idx: int):
    # Progress in [0, 1); frame_idx = N_FRAMES wraps identically to frame_idx = 0
    phase = (frame_idx % N_FRAMES) / float(N_FRAMES)
    px = RECT_X0 + phase * RECT_W
    particle_patch.center = (px, PARTICLE_Y)

    artists = [particle_patch]
    for i, ghost in enumerate(ghost_patches):
        gx = wrap_x(px - (i + 1) * GHOST_SPACING)
        ghost.center = (gx, PARTICLE_Y)
        artists.append(ghost)

    return artists


if __name__ == "__main__":
    import sys
    from pathlib import Path

    # Determine output directory
    if len(sys.argv) > 1:
        output_dir = Path(sys.argv[1])
    else:
        # Default: figures/ directory
        output_dir = Path(__file__).parent.parent / "figures"

    output_dir.mkdir(parents=True, exist_ok=True)

    mp4_path = output_dir / "periodic_particle.mp4"
    gif_path = output_dir / "periodic_particle.gif"

    print(f"Gerando animação de discretização periódica...")
    print(f"Dimensões: {CANVAS_W}x{CANVAS_H} px @ {DPI} DPI")
    print(f"Duração: {DURATION} s @ {FPS} fps ({N_FRAMES} frames)")

    anim = animation.FuncAnimation(
        fig,
        update,
        frames=N_FRAMES,
        interval=1000.0 / FPS,
        blit=True,
    )

    # Check for FFMpeg availability
    import subprocess
    ffmpeg_available = False
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True, timeout=5)
        ffmpeg_available = True
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        pass

    # Save MP4 (H.264, 30 fps) if FFMpeg is available
    if ffmpeg_available:
        print(f"Salvando MP4 em {mp4_path}...")
        try:
            mp4_writer = animation.FFMpegWriter(
                fps=FPS,
                codec="libx264",
                bitrate=-1,
                extra_args=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
            )
            anim.save(str(mp4_path), writer=mp4_writer, dpi=DPI)
        except Exception as e:
            print(f"Erro ao salvar MP4: {e}")
            print("Continuando com GIF apenas...")
    else:
        print("FFMpeg não encontrado. Pulando geração de MP4.")

    # Save seamless looping GIF
    print(f"Salvando GIF em {gif_path}...")
    try:
        gif_writer = animation.PillowWriter(fps=FPS)
        anim.save(str(gif_path), writer=gif_writer, dpi=DPI)
        print(f"GIF salvo com sucesso!")
    except Exception as e:
        print(f"Erro ao salvar GIF: {e}")

    print("Concluído!")
    plt.close(fig)