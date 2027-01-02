package jp.oror.reborn.metro;

import java.util.Random;

/**
 * (r121) One ball of the great machine, as it falls: between the pins of its board, over three trays full of holes, and across the field of ice to the one hole that pays. No lot is drawn for it: what becomes of it is where it
 * rolls. All in the machine's own measure: x to the right, y up, z toward him who plays; ten steps to a second.
 */
final class MireBall {
    /** What has been done to the machine: the pins bent apart, the balls a hair smaller, the fans still, and how often the case has been struck for this ball. */
    record Case(boolean pins, boolean small, boolean still, int knocks) {
    }

    static final int BOARD = 0, TRAY = 1, FIELD = 4, LOST = 5, GOLD = 6;
    private static final double[][][] HOLES = {{{-3, 1}, {3, 1}}, {{-4, 1}, {4, 1}, {-2, 2}, {2, 2}}, {{-4, 0}, {4, 0}, {-2, 1}, {2, 1}, {-3, 2}, {3, 2}, {0, 0}}};
    /** The holes of the field, as they are in the ice. */
    private static final double[][] ICE = ice();
    static final double[] TOP = {14.5, 11.5, 8.5, -.5};
    private static final double[] BACK = {-19, -15, -11, -6};

    int stage, age;
    double x, y, z, vx, vy, vz;

    MireBall(Random r) {
        this.x = (r.nextDouble() - .5) * 9;
        this.y = 29;
        this.z = -21.5;
    }

    private static double[][] ice() {
        java.util.List<double[]> a = new java.util.ArrayList<>();
        for (int x = -8; x <= 8; x++) {
            for (int z = -4; z <= 10; z += 2) {
                if (Math.floorMod(x, 4) == (Math.floorMod(Math.floorDiv(z, 2), 2) == 1 ? 0 : 2) && !(Math.abs(x) <= 1 && z >= 7 && z <= 9)) {
                    a.add(new double[] {x, z});
                }
            }
        }
        return a.toArray(new double[0][]);
    }

    /** A tenth of a second. What has become of it: the stage it is at. */
    int step(Random r, Case c) {
        this.age++;
        double size = c.small ? .30 : .44;
        if (this.stage == BOARD) {
            this.vy = Math.max(-.62, this.vy - .07);
            this.y += this.vy;
            this.x += this.vx;
            this.vx *= .97;
            int row = (int) Math.floor(this.y / 2), was = (int) Math.floor((this.y - this.vy) / 2);
            if (row != was && this.y > 15 && this.y < 29) {             // a row of pins: every second place has one
                double pin = Math.rint((this.x - (row & 1)) / 2) * 2 + (row & 1), d = this.x - pin;
                if (Math.abs(d) < size + .25) {
                    this.vx = (d >= 0 ? 1 : -1) * (.10 + r.nextDouble() * .14);
                    this.vy = .12;
                }
            }
            if (Math.abs(this.x) > 6) {
                this.x = Math.copySign(6, this.x);
                this.vx = -this.vx * .5;
            }
            if (this.y <= TOP[0] + .3) {                                // at the foot of the board a mouth, and it is narrow
                double mouth = c.pins ? 4.2 : 1.5;
                if (Math.abs(this.x) > mouth) {
                    return this.stage = LOST;
                }
                land(r, 0);
            }
            return this.stage;
        }
        int k = this.stage - TRAY;
        double[][] holes = k == 3 ? ICE : HOLES[k];
        this.x += this.vx;
        this.z += this.vz;
        double wide = k == 3 ? 8.2 : 5.3;
        if (Math.abs(this.x) > wide) {
            this.x = Math.copySign(wide, this.x);
            this.vx = -this.vx * .6;
        }
        for (double[] h : holes) {
            double hz = k == 3 ? h[1] : BACK[k] + h[1], dx = h[0] - this.x, dz = hz - this.z, d = Math.sqrt(dx * dx + dz * dz);
            if (d < (k == 3 ? .46 : .5) + (c.small ? -.08 : .08)) {
                this.x = h[0];
                this.z = hz;
                return this.stage = LOST;
            }
            if (d < 1.25) {                                             // the rim leans in
                this.vx += dx / d * .012;
                this.vz += dz / d * .008;
            }
        }
        if (k < 3) {                                                    // a tray: dished to its middle; over the lip there, and only there
            double front = BACK[k] + 2.6;
            this.vx += -this.x * (c.pins ? .011 : .007) + (r.nextDouble() - .5) * .05;
            this.vx *= .95;
            this.vz = this.z < front ? Math.min(.16, this.vz + .02) : 0;
            if (this.z >= front) {
                this.z = front;
                if (Math.abs(this.x) < (c.small ? .8 : .55)) {
                    land(r, k + 1);
                } else if (this.age > 420) {
                    return this.stage = LOST;
                }
            }
            return this.stage;
        }
        // the field: it runs toward him who plays, slower and slower; over the last of it the fans blow, out from the gold hole
        this.vx += (r.nextDouble() - .5) * .045 + (c.knocks > 0 ? -this.x * .0045 * Math.min(3, c.knocks) : 0);
        this.vz = Math.max(.085, this.vz * .988);
        double gx = -this.x, gz = 8 - this.z, g = Math.sqrt(gx * gx + gz * gz);
        if (g < 4.5 && g > .01) {
            double f = c.still ? .018 : -.055;
            this.vx += gx / g * f;
            this.vz += gz / g * f * (c.still ? .6 : 1);
        }
        this.vx *= .96;
        if (g < .62) {
            return this.stage = GOLD;
        }
        if (this.z > 10.6 || this.age > 900) {
            return this.stage = LOST;
        }
        return this.stage;
    }

    private void land(Random r, int k) {
        this.stage = TRAY + k;
        this.y = TOP[k];
        this.z = BACK[k];
        this.vy = 0;
        this.vx = this.vx * .3 + (r.nextDouble() - .5) * (k == 3 ? .22 : .30);
        this.vz = k == 3 ? .30 : .05;
        if (k > 0 && k < 3) {
            this.x = (r.nextDouble() - .5) * 2.4;
        }
    }

    /** Of so many balls, how many of a million find the gold hole so; and how long they are on their way at the longest. */
    static long[] odds(long seed, int n, Case c) {
        Random r = new Random(seed);
        long gold = 0, most = 0;
        for (int i = 0; i < n; i++) {
            MireBall b = new MireBall(r);
            while (b.step(r, c) < LOST) {
            }
            gold += b.stage == GOLD ? 1 : 0;
            most = Math.max(most, b.age);
        }
        return new long[] {gold * 1_000_000 / n, most};
    }
}
