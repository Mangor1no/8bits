/* The slow part of plate.look, in C: which bit of a plate each pixel sees. plate.py compiles it by itself where there is a C compiler and does the same in Python where there is none; both give the same numbers to
the last bit (so no fused multiply-adds: -ffp-contract=off), and python3 -m lib.plate checks that. */
#include <math.h>
#include <stdlib.h>

typedef double V[3];
typedef struct { double x, y, near, px, py, pz, nx, ny, nz, cap; } Px;
typedef struct { const double *rings; double *flat, *nor; int n, w, h, x0, y0, hard; double c, s; Px *at; char *is; int *order, many; } Work;

static double dot(const double *a, const double *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static void cross(const double *a, const double *b, double *o) { double x = a[1] * b[2] - a[2] * b[1], y = a[2] * b[0] - a[0] * b[2], z = a[0] * b[1] - a[1] * b[0]; o[0] = x; o[1] = y; o[2] = z; }
static void unit(const double *v, double *o) { double d = sqrt(dot(v, v)); if (d == 0) d = 1; double x = v[0] / d, y = v[1] / d, z = v[2] / d; o[0] = x; o[1] = y; o[2] = z; }
static double low(double a, double b, double c) { double m = a; if (b < m) m = b; if (c < m) m = c; return m; }
static double high(double a, double b, double c) { double m = a; if (b > m) m = b; if (c > m) m = c; return m; }

static void put(Work *k, int i0, int i1, int i2, int cap, const double *face)
{
    const double *P = k->flat + 3 * i0, *Q = k->flat + 3 * i1, *R = k->flat + 3 * i2;
    double x0 = P[0], y0 = P[1], x1 = Q[0], y1 = Q[1], x2 = R[0], y2 = R[1];
    double area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
    if (fabs(area) < 1e-9) return;
    int ya = (int)floor(low(y0, y1, y2) - .5), yb = (int)ceil(high(y0, y1, y2) + .5), xa = (int)floor(low(x0, x1, x2) - .5), xb = (int)ceil(high(x0, x1, x2) + .5);
    for (int y = ya; y < yb; y++)
        for (int x = xa; x < xb; x++) {
            double px = x + .5, py = y + .5;
            double b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / area;
            double c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / area;
            double a = 1 - b - c;
            if (a < -1e-6 || b < -1e-6 || c < -1e-6) continue;
            double near = a * P[2] + b * Q[2] + c * R[2];
            int q = (y - k->y0) * k->w + (x - k->x0);
            Px *o = k->at + q;
            if (k->is[q] && o->near >= near) continue;
            const double *A = k->rings + 3 * i0, *B = k->rings + 3 * i1, *C = k->rings + 3 * i2;
            V nn;
            if (!k->hard && !cap) {
                const double *E = k->nor + 3 * i0, *F = k->nor + 3 * i1, *G = k->nor + 3 * i2;
                V m = { a * E[0] + b * F[0] + c * G[0], a * E[1] + b * F[1] + c * G[1], a * E[2] + b * F[2] + c * G[2] };
                unit(m, nn);
            } else { nn[0] = face[0]; nn[1] = face[1]; nn[2] = face[2]; }
            V across = { k->c, k->s, 0 }, to_us = { -k->s, k->c, 0 };
            if (!k->is[q]) k->order[k->many++] = q;
            k->is[q] = 1;
            o->x = x; o->y = y; o->near = near; o->cap = cap;
            o->px = a * A[0] + b * B[0] + c * C[0]; o->py = a * A[1] + b * B[1] + c * C[1]; o->pz = a * A[2] + b * B[2] + c * C[2];
            o->nx = dot(nn, across); o->ny = nn[2]; o->nz = dot(nn, to_us);
        }
}

/* rings, world: m * n points (world may be missing: then frame says where they are: its middle, its forward, right and up); out: room for `room` pixels. Returns how many pixels it fills, or -1 if there are more. */
int look(const double *rings, const double *world, int m, int n, const double *frame, double c, double s, double depth, double sx, double sy, int hard, int caps, int inside, Px *out, int room)
{
    int t = m * n, got = 0;
    double *flat = malloc(sizeof(double) * 3 * t), *nor = hard ? 0 : malloc(sizeof(double) * 3 * t);
    double *own = 0;
    const double *up = frame + 9;
    V to_us = { -s, c, 0 };
    if (!world) {
        own = malloc(sizeof(double) * 3 * t);
        for (int i = 0; i < t; i++)
            for (int q = 0; q < 3; q++) own[3 * i + q] = frame[q] + rings[3 * i] * frame[3 + q] + rings[3 * i + 1] * frame[6 + q] + rings[3 * i + 2] * frame[9 + q];
        world = own;
    }
    double x0 = 1e18, y0 = 1e18, x1 = -1e18, y1 = -1e18;
    for (int i = 0; i < t; i++) {
        const double *q = world + 3 * i;
        double *f = flat + 3 * i;
        f[0] = q[0] * c + q[1] * s + sx;
        f[1] = q[2] + depth * (q[0] * s - q[1] * c) + sy;
        f[2] = dot(q, to_us) + depth * q[2];
        if (f[0] < x0) x0 = f[0]; if (f[0] > x1) x1 = f[0]; if (f[1] < y0) y0 = f[1]; if (f[1] > y1) y1 = f[1];
    }
    if (!hard)
        for (int j = 0; j < m; j++)
            for (int i = 0; i < n; i++) {
                const double *a = world + 3 * (j * n + (i + n - 1) % n), *b = world + 3 * (j * n + (i + 1) % n);
                const double *d = world + 3 * ((j ? j - 1 : 0) * n + i), *e = world + 3 * ((j + 1 < m ? j + 1 : m - 1) * n + i);
                V u = { b[0] - a[0], b[1] - a[1], b[2] - a[2] }, w = { e[0] - d[0], e[1] - d[1], e[2] - d[2] }, k;
                cross(u, w, k);
                unit(k, nor + 3 * (j * n + i));
            }
    Work k = { rings, flat, nor, n, 0, 0, (int)floor(x0) - 2, (int)floor(y0) - 2, hard, c, s, 0, 0, 0, 0 };
    k.w = (int)ceil(x1) + 3 - k.x0;
    k.h = (int)ceil(y1) + 3 - k.y0;
    k.at = malloc(sizeof(Px) * k.w * k.h);
    k.is = calloc(k.w * k.h, 1);
    k.order = malloc(sizeof(int) * k.w * k.h);
    V e0 = { to_us[0], to_us[1], depth }, eye;
    unit(e0, eye);
    for (int j = 0; j < m - 1; j++)
        for (int i = 0; i < n; i++) {
            int a = j * n + i, b = j * n + (i + 1) % n, cc = (j + 1) * n + (i + 1) % n, d = (j + 1) * n + i;
            const double *A = world + 3 * a, *B = world + 3 * b, *C = world + 3 * cc, *D = world + 3 * d;
            V u = { C[0] - A[0], C[1] - A[1], C[2] - A[2] }, w = { D[0] - B[0], D[1] - B[1], D[2] - B[2] }, nn;
            cross(u, w, nn);
            if (dot(nn, nn) < 1e-12) continue;
            unit(nn, nn);
            if (dot(nn, eye) <= 0) {
                if (!inside) continue;
                nn[0] = -nn[0]; nn[1] = -nn[1]; nn[2] = -nn[2];
            }
            put(&k, a, b, cc, 0, nn);
            put(&k, a, cc, d, 0, nn);
        }
    if (caps)
        for (int e = 0; e < 2; e++) {
            int j = e ? m - 1 : 0, cap = e ? 1 : -1;
            V nn = { cap * up[0], cap * up[1], cap * up[2] };
            if (dot(nn, eye) > 0)
                for (int i = 1; i < n - 1; i++)
                    put(&k, j * n, j * n + i, j * n + i + 1, cap, nn);
        }
    if (k.many > room) got = -1;
    else for (; got < k.many; got++) out[got] = k.at[k.order[got]];          /* in the order Python meets them, too */
    free(own); free(flat); free(nor); free(k.at); free(k.is); free(k.order);
    return got;
}
