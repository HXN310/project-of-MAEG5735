%% Fuzzy Logic Adaptive Climate Control for an Automated Greenhouse
%  Digital-twin benchmark: ON/OFF relay vs tuned PID vs Mamdani fuzzy logic
%
%  Companion to simulate_greenhouse.py. It reads disturbance.csv, which holds
%  the exact sensor-noise sequence used by the Python run, so the three
%  controllers here reproduce the same numbers point for point.
%
%  Run:  open this file in MATLAB and press F5, or type  greenhouse_fuzzy
%
%  Outputs
%    Fig. 1  temperature tracking over 72 h
%    Fig. 2  electrical energy breakdown (stacked bars)
%    Fig. 3  membership functions of the 5 linguistic terms
%    Fig. 4  rule table + interpolated control surface
%    A metric table in the command window

clear; clc; close all;

% MATLAB R2025+ ships a dark theme by default. Pin the figure style so the
% plots look the same on every machine (and match the slide deck).
set(0, 'DefaultFigureColor', 'w');
set(0, 'DefaultAxesColor', 'w');
set(0, 'DefaultAxesXColor', [0.15 0.15 0.15]);
set(0, 'DefaultAxesYColor', [0.15 0.15 0.15]);
set(0, 'DefaultAxesZColor', [0.15 0.15 0.15]);
set(0, 'DefaultTextColor', [0.05 0.05 0.05]);
set(0, 'DefaultAxesTitleFontWeight', 'bold');
set(0, 'DefaultLegendTextColor', [0.15 0.15 0.15]);

%% ------------------------------------------------------------------------
%  1. Plant and scenario parameters (100 m2 single-span glasshouse)
%  ------------------------------------------------------------------------
A_FLOOR      = 100.0;        % m2
V_AIR        = 300.0;        % m3
RHO_CP       = 1.2 * 1005.0; % J/(m3 K)
C_THERMAL    = 1.1e6;        % J/K effective thermal capacitance
UA_LOSS      = 320.0;        % W/K envelope conduction

SOLAR_TRANS  = 0.62;         % glass transmissivity
SHADE_ALBEDO = 0.20;         % effective solar fraction retained as heat
EVAP_LOAD    = 0.45;         % crop transpiration share

P_HEAT_MAX   = 9000.0;       % W  heater
P_PAD_MAX    = 5200.0;       % W  fan-pad evaporative cooling
ACH_FAN_MAX  = 12.0;         % air changes per hour at full ventilation
P_FAN_MAX    = 900.0;        % W  electrical, ventilation fan
P_HUM_MAX    = 900.0;        % W equivalent, humidifier
P_DEHUM_MAX  = 1200.0;       % W equivalent, dehumidifier

T_DAY   = 24.0;
T_NIGHT = 21.5;
RH_SP   = 0.65;

DT    = 30.0;                % s control / integration step
HOURS = 72.0;
N     = round(HOURS * 3600 / DT);
SAMPLE = 30;                 % store every 30 steps -> 15 min

%% ------------------------------------------------------------------------
%  2. Disturbance sequence
%  ------------------------------------------------------------------------
if isfile('disturbance.csv')
    M       = readmatrix('disturbance.csv', 'NumHeaderLines', 1);
    noise_T = M(:, 2);
    noise_R = M(:, 3);
    noise_src = 'disturbance.csv  (bit-identical to the Python run)';
else
    rng(7);
    noise_T = 0.12  * randn(N, 1);
    noise_R = 0.006 * randn(N, 1);
    noise_src = 'local RNG  (disturbance.csv not found)';
end
fprintf('Disturbance source: %s\n\n', noise_src);

%% ------------------------------------------------------------------------
%  3. Run the three controllers on the identical trace
%  ------------------------------------------------------------------------
names = {'On-Off', 'PID', 'Fuzzy'};
R = cell(1, 3);
TR = cell(1, 3);

for i = 1:3
    [Ttmp, rtmp] = simulate_controller(names{i}, noise_T, noise_R, ...
        A_FLOOR, V_AIR, RHO_CP, C_THERMAL, UA_LOSS, SOLAR_TRANS, ...
        SHADE_ALBEDO, EVAP_LOAD, P_HEAT_MAX, P_PAD_MAX, ACH_FAN_MAX, ...
        P_FAN_MAX, P_HUM_MAX, P_DEHUM_MAX, T_DAY, T_NIGHT, RH_SP, DT, N, SAMPLE);
    TR{i} = Ttmp;
    R{i}  = rtmp;
end

%% ------------------------------------------------------------------------
%  4. Metric table
%  ------------------------------------------------------------------------
fprintf('%-12s %9s %8s %9s %9s %9s %9s\n', ...
        'Controller', 'RMSE_K', 'MAE_K', 'MaxDev_K', 'RH_pct', 'kWh', 'Travel');
for i = 1:3
    r = R{i};
    fprintf('%-12s %9.3f %8.3f %9.3f %9.2f %9.2f %9.1f\n', ...
            r.name, r.rmse, r.mae, r.maxdev, r.rh_rmse, r.energy, r.travel);
end

d_energy = (R{1}.energy - R{3}.energy) / R{1}.energy * 100;
d_rmse   = (R{1}.rmse   - R{3}.rmse)   / R{1}.rmse   * 100;
d_travel = (R{1}.travel - R{3}.travel) / R{1}.travel * 100;
fprintf('\nFuzzy versus installed ON/OFF thermostat:\n');
fprintf('  energy %+6.1f %%   RMSE %+6.1f %%   travel %+6.1f %%\n\n', ...
        -d_energy, -d_rmse, -d_travel);

%% ------------------------------------------------------------------------
%  5. Figures -- same palette as the slide deck
%  ------------------------------------------------------------------------
C_ACCENT = [231 111  81] / 255;   % warm
C_BLUE   = [ 62 109 168] / 255;   % PID
C_GREEN  = [ 45 106  79] / 255;   % fuzzy
C_DARK   = [ 11  47  36] / 255;
C_GREY   = [169 184 176] / 255;

% --- Fig. 1: temperature tracking -----------------------------------------
f1 = figure('Name', 'Temperature tracking', 'Color', 'w', ...
             'Position', [80 80 1180 520]);
hold on; grid on; box off;
t = TR{3}.t;
plot(t, TR{3}.T_out, ':',  'Color', C_GREY,  'LineWidth', 1.1);
plot(t, TR{3}.T_sp,  '--', 'Color', C_DARK,  'LineWidth', 1.3);
plot(TR{1}.t, TR{1}.T_in, '-',  'Color', C_ACCENT, 'LineWidth', 1.6);
plot(TR{2}.t, TR{2}.T_in, '-',  'Color', C_BLUE,   'LineWidth', 1.6);
plot(TR{3}.t, TR{3}.T_in, '-',  'Color', C_GREEN,  'LineWidth', 2.2);
xlim([0 HOURS]); ylim([5 30]);
xlabel('Elapsed time (h)');
ylabel('Temperature (\circC)');
title('72-hour temperature tracking on an identical weather trace');
legend({'Outdoor', 'Set-point', 'ON/OFF', 'PID', 'Fuzzy'}, ...
       'Location', 'northoutside', 'Orientation', 'horizontal');
legend boxoff;

% --- Fig. 2: energy breakdown ---------------------------------------------
f2 = figure('Name', 'Energy', 'Color', 'w', 'Position', [120 120 720 480]);
E = zeros(3, 4);
for i = 1:3
    E(i, :) = [R{i}.e_heat, R{i}.e_fan, R{i}.e_hum, R{i}.e_dehum];
end
b = bar(E, 'stacked');
cols = [C_ACCENT; C_GREEN; [82 155 122]/255; [244 162 97]/255];
for k = 1:4
    b(k).FaceColor = cols(k, :);
    b(k).EdgeColor = 'none';
end
grid on; box off;
set(gca, 'XTickLabel', names);
ylabel('Electrical energy over 72 h (kWh)');
title('Where the energy goes');
legend({'Heating', 'Ventilation', 'Humidification', 'Dehumidification'}, ...
       'Location', 'northoutside', 'Orientation', 'horizontal');
legend boxoff;

% --- Fig. 3: membership functions -----------------------------------------
f3 = figure('Name', 'Membership functions', 'Color', 'w', ...
             'Position', [160 160 640 420]);
hold on; grid on; box off;
terms  = {'NB', 'NS', 'Z', 'PS', 'PB'};
ctr    = [-1 -0.5 0 0.5 1];
tcols  = [C_DARK; [82 155 122]/255; C_GREEN; [244 162 97]/255; C_ACCENT];
xs = linspace(-1, 1, 401);
for k = 1:5
    c  = ctr(k);
    mu = arrayfun(@(x) tri_mf(x, c-0.5, c, c+0.5), xs);
    plot(xs, mu, 'LineWidth', 2.0, 'Color', tcols(k, :));
end
xlim([-1 1]); ylim([0 1.05]);
xlabel('normalised error  e / e_{max}');
ylabel('membership  \mu');
title('Five triangular linguistic terms per variable');
legend(terms, 'Location', 'northoutside', 'Orientation', 'horizontal');
legend boxoff;

% --- Fig. 4: rule table + control surface ---------------------------------
f4 = figure('Name', 'Rule base', 'Color', 'w', 'Position', [200 200 980 460]);
subplot(1, 2, 1);
RULE = [ -1.0 -1.0 -1.0 -0.5  0.0
         -1.0 -1.0 -0.5  0.0  0.5
         -1.0 -0.5  0.0  0.5  1.0
         -0.5  0.0  0.5  1.0  1.0
          0.0  0.5  1.0  1.0  1.0];
imagesc(RULE); axis square;
colormap(gca, [0.75 0.22 0.17; 0.88 0.54 0.43; 0.95 0.91 0.87; ...
               0.62 0.82 0.70; 0.18 0.42 0.31]);
clim([-1 1]);
set(gca, 'XTick', 1:5, 'XTickLabel', terms, ...
         'YTick', 1:5, 'YTickLabel', terms);
xlabel('error-rate'); ylabel('error  e');
title('5\times5 rule table (consequent \Deltau)');
for i = 1:5
    for j = 1:5
        if abs(RULE(i, j)) > 0.6
            tc = 'w';
        else
            tc = 'k';
        end
        text(j, i, sprintf('%+.1f', RULE(i, j)), ...
             'HorizontalAlignment', 'center', 'Color', tc, ...
             'FontWeight', 'bold', 'FontSize', 10);
    end
end

subplot(1, 2, 2);
[SX, SY] = meshgrid(linspace(-1, 1, 11), linspace(-1, 1, 11));
SZ = zeros(size(SX));
for i = 1:11
    for j = 1:11
        SZ(i, j) = fuzzy_increment(SX(i, j), SY(i, j), RULE);
    end
end
surf(SX, SY, SZ, 'EdgeColor', 'none');
colormap(gca, [0.75 0.22 0.17; 0.88 0.54 0.43; 0.95 0.91 0.87; ...
               0.62 0.82 0.70; 0.18 0.42 0.31]);
clim([-1 1]); view(135, 30); grid on; box off;
xlabel('error-rate'); ylabel('error'); zlabel('\Deltau');
title('Interpolated control surface');

%% ------------------------------------------------------------------------
%  Optional: write the four figures to PNG.
%  exportgraphics with an explicit BackgroundColor is the supported way to
%  get a white background on the dark theme (InvertHardcopy is deprecated).
%  Uncomment these four lines when you need image files for the report.
%  ------------------------------------------------------------------------
% exportgraphics(f1, 'fig1_tracking.png',   'Resolution', 150, 'BackgroundColor', 'white');
% exportgraphics(f2, 'fig2_energy.png',     'Resolution', 150, 'BackgroundColor', 'white');
% exportgraphics(f3, 'fig3_membership.png', 'Resolution', 150, 'BackgroundColor', 'white');
% exportgraphics(f4, 'fig4_rulebase.png',   'Resolution', 150, 'BackgroundColor', 'white');

%% ========================================================================
%  LOCAL FUNCTIONS
%  ========================================================================

function [T, r] = simulate_controller(name, noise_T, noise_R, ...
        A_FLOOR, V_AIR, RHO_CP, C_THERMAL, UA_LOSS, SOLAR_TRANS, ...
        SHADE_ALBEDO, EVAP_LOAD, P_HEAT_MAX, P_PAD_MAX, ACH_FAN_MAX, ...
        P_FAN_MAX, P_HUM_MAX, P_DEHUM_MAX, T_DAY, T_NIGHT, RH_SP, DT, N, SAMPLE)

    t_in = 20.0;
    rh_in = 0.70;

    a_heat = 0; a_vent = 0; a_hum = 0; a_dehum = 0;
    lag = DT / 90.0;                    % 90 s actuator time constant

    energy = zeros(1, 4);               % heat fan hum dehum (J)
    tv = 0;                              % actuator total variation
    prev = zeros(1, 4);

    % controller state
    st.u_t = 0; st.u_rh = 0; st.h_t = 0; st.h_rh = 0;
    st.i_t = 0; st.i_rh = 0; st.hold = 0; st.hyst = zeros(1, 4);

    nS = floor(N / SAMPLE) + 1;
    T.t = zeros(nS, 1); T.T_in = zeros(nS, 1); T.RH_in = zeros(nS, 1);
    T.T_sp = zeros(nS, 1); T.T_out = zeros(nS, 1);
    T.heat = zeros(nS, 1); T.vent = zeros(nS, 1);
    idx = 0;

    for k = 1:N
        t_s = (k - 1) * DT / 3600;
        [t_out, solar, rh_out] = outdoor_conditions(t_s);
        [t_sp, rh_sp] = set_point(t_s, T_DAY, T_NIGHT, RH_SP);

        e_t  = t_sp  - (t_in  + noise_T(k));
        e_rh = rh_sp - (rh_in + noise_R(k));

        [cmd, st] = controller_step(name, st, e_t, e_rh, DT);

        a_heat  = a_heat  + (cmd(1) - a_heat)  * lag;
        a_vent  = a_vent  + (cmd(2) - a_vent)  * lag;
        a_hum   = a_hum   + (cmd(3) - a_hum)   * lag;
        a_dehum = a_dehum + (cmd(4) - a_dehum) * lag;

        uh = a_heat; uv = a_vent; uhu = a_hum; ude = a_dehum;
        if uh > 0.05
            uv = 0.0;                   % hardware interlock
        end

        q_solar  = SOLAR_TRANS * SHADE_ALBEDO * solar * A_FLOOR;
        q_transp = EVAP_LOAD * q_solar;
        q_loss   = UA_LOSS * (t_in - t_out);
        q_heat   = P_HEAT_MAX * uh;
        ach      = ACH_FAN_MAX * uv;
        q_vent   = RHO_CP * V_AIR * ach / 3600.0 * (t_in - t_out);
        q_pad    = P_PAD_MAX * uv;

        dT   = (q_heat - q_loss + q_solar - q_transp - q_vent - q_pad) ...
               * DT / C_THERMAL;
        t_in = t_in + dT;

        d_rh = (0.55 * (rh_out - rh_in) * ach / 12.0 ...
                + 0.020 * (q_solar / 30000.0) * (1.0 - rh_in) ...
                + 0.055 * uhu - 0.070 * ude) * DT / 3600.0;
        rh_in = min(0.98, max(0.20, rh_in + d_rh));

        energy = energy + [P_HEAT_MAX P_FAN_MAX P_HUM_MAX P_DEHUM_MAX] ...
                          .* [uh uv uhu ude] * DT;

        now = [uh uv uhu ude];
        tv  = tv + sum(abs(now - prev));
        prev = now;

        if mod(k - 1, SAMPLE) == 0
            idx = idx + 1;
            T.t(idx)     = t_s;
            T.T_in(idx)  = t_in;
            T.RH_in(idx) = rh_in;
            T.T_sp(idx)  = t_sp;
            T.T_out(idx) = t_out;
            T.heat(idx)  = uh;
            T.vent(idx)  = uv;
        end
    end

    T.t = T.t(1:idx); T.T_in = T.T_in(1:idx); T.RH_in = T.RH_in(1:idx);
    T.T_sp = T.T_sp(1:idx); T.T_out = T.T_out(1:idx);
    T.heat = T.heat(1:idx); T.vent = T.vent(1:idx);

    % ---- metrics over the last 54 h (18 h warm-up discarded) -------------
    keep  = T.t > 18.0;
    err   = T.T_in(keep) - T.T_sp(keep);
    rh_e  = T.RH_in(keep) - RH_SP;

    r.name    = name;
    r.rmse    = sqrt(mean(err .^ 2));
    r.mae     = mean(abs(err));
    r.maxdev  = max(abs(err));
    r.rh_rmse = sqrt(mean(rh_e .^ 2)) * 100;
    r.energy  = sum(energy) / 3.6e6;
    r.travel  = tv / (N * DT / 3600.0) * 24;
    r.e_heat  = energy(1) / 3.6e6;
    r.e_fan   = energy(2) / 3.6e6;
    r.e_hum   = energy(3) / 3.6e6;
    r.e_dehum = energy(4) / 3.6e6;
end

% -------------------------------------------------------------------------
function [cmd, st] = controller_step(name, st, e_t, e_rh, dt)

    band_t = 0.30; band_rh = 0.025; dwell = 30.0;

    switch name
        case 'On-Off'
            st.hold = st.hold + dt;
            want = zeros(1, 4);
            if e_t > band_t
                want(1) = 1.0;
            elseif e_t < -band_t
                want(1) = -1.0;
            else
                want(1) = st.hyst(1);
            end
            if e_t < -band_t
                want(2) = 1.0;
            elseif e_t > band_t
                want(2) = -1.0;
            else
                want(2) = st.hyst(2);
            end
            if e_rh > band_rh
                want(3) = 1.0;
            elseif e_rh < -band_rh
                want(3) = -1.0;
            else
                want(3) = st.hyst(3);
            end
            if e_rh < -band_rh
                want(4) = 1.0;
            elseif e_rh > band_rh
                want(4) = -1.0;
            else
                want(4) = st.hyst(4);
            end
            if st.hold >= dwell || abs(e_t) > 4 * band_t ...
                    || abs(e_rh) > 4 * band_rh
                st.hold = 0.0;
                st.hyst = want;
            end
            cmd = max(0.0, st.hyst);

        case 'PID'
            kp = 0.50; ki = 0.015; kd = 0.8;

            d_t     = (e_t - st.h_t) / dt;
            st.h_t  = e_t;
            st.i_t  = max(-25.0, min(25.0, st.i_t + e_t * dt));
            u_t     = kp * e_t + ki * st.i_t + kd * d_t;
            heat    = max(0.0, min(1.0,  u_t));
            vent    = max(0.0, min(1.0, -u_t));

            d_rh    = (e_rh - st.h_rh) / dt;
            st.h_rh = e_rh;
            st.i_rh = max(-0.8, min(0.8, st.i_rh + e_rh * dt));
            u_rh    = 7.0 * e_rh + 0.040 * st.i_rh + 45.0 * d_rh;
            cmd = [heat, vent, max(0.0, min(1.0, u_rh)), ...
                              max(0.0, min(1.0, -u_rh))];

        case 'Fuzzy'
            RULE = [ -1.0 -1.0 -1.0 -0.5  0.0
                     -1.0 -1.0 -0.5  0.0  0.5
                     -1.0 -0.5  0.0  0.5  1.0
                     -0.5  0.0  0.5  1.0  1.0
                      0.0  0.5  1.0  1.0  1.0];

            e_n   = max(-1.0, min(1.0, e_t / 6.0));
            de_n  = max(-1.0, min(1.0, (e_t - st.h_t) / dt / 0.08));
            st.h_t = e_t;
            du    = fuzzy_increment(e_n, de_n, RULE);
            if abs(du) > 0.02
                st.u_t = max(-1.0, min(1.0, st.u_t + 0.52 * du));
            end

            e_rn   = max(-1.0, min(1.0, e_rh / 0.25));
            dr_n   = max(-1.0, min(1.0, (e_rh - st.h_rh) / dt / 0.004));
            st.h_rh = e_rh;
            du_rh  = fuzzy_increment(e_rn, dr_n, RULE);
            if abs(e_rh) < 0.012
                st.u_rh = 0.0;
            else
                st.u_rh = max(-1.0, min(1.0, 2.2 * du_rh));
            end

            cmd = [max(0.0, st.u_t), max(0.0, -st.u_t), ...
                   max(0.0, st.u_rh), max(0.0, -st.u_rh)];
    end
end

% -------------------------------------------------------------------------
function mu = membership_vec(x)
    mu = [tri_mf(x, -2.0, -1.0, -0.5), ...
          tri_mf(x, -1.0, -0.5,  0.0), ...
          tri_mf(x, -0.5,  0.0,  0.5), ...
          tri_mf(x,  0.0,  0.5,  1.0), ...
          tri_mf(x,  0.5,  1.0,  2.0)];
end

% -------------------------------------------------------------------------
function v = tri_mf(x, a, b, c)
    if x <= a || x >= c
        v = 0.0;
    elseif x == b
        v = 1.0;
    elseif x < b
        v = (x - a) / (b - a);
    else
        v = (c - x) / (c - b);
    end
end

% -------------------------------------------------------------------------
function du = fuzzy_increment(e_n, de_n, RULE)
    mu_e  = membership_vec(e_n);
    mu_de = membership_vec(de_n);
    W     = mu_e(:) * mu_de(:)';          % 5 x 5 firing strengths
    w     = W(:);
    s     = sum(w);
    if s < 1e-9
        du = 0.0;
    else
        du = sum(w .* RULE(:)) / s;       % centroid of the clipped consequents
    end
end

% -------------------------------------------------------------------------
function [t_out, solar, rh_out] = outdoor_conditions(t_h)
    t_out = 14.0 + 9.0 * sin(2 * pi * (t_h - 9.0) / 24.0);
    if t_h >= 40.0 && t_h < 47.0
        t_out = t_out - 5.0 * sin(pi * (t_h - 40.0) / 7.0);   % cold front
    end

    solar = max(0.0, 760.0 * sin(pi * (mod(t_h, 24.0) - 6.0) / 12.0));
    cloud = 0.62 + 0.38 * sin(2 * pi * t_h / 6.7 + 1.1) ...
                    * sin(2 * pi * t_h / 11.3);
    solar = solar * max(0.25, min(1.0, cloud));

    rh_out = 0.72 - 0.22 * sin(2 * pi * (t_h - 13.0) / 24.0);
end

% -------------------------------------------------------------------------
function [t_sp, rh_target] = set_point(t_h, t_day, t_night, rh_const)
    h = mod(t_h, 24.0);
    t_sp = t_night;
    if h >= 7.0 && h < 21.0
        t_sp = t_day;
    end
    rh_target = rh_const;
end

