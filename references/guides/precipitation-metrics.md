# Precipitation Evaluation Metrics & Applicability

## Continuous Metrics
| Metric | Formula | Ideal | Pitfalls & Applicability |
|---|---|---|---|
| **CC ($r$)** | $\frac{\sum (O_i - \bar{O})(P_i - \bar{P})}{\sqrt{\sum (O_i - \bar{O})^2 \sum (P_i - \bar{P})^2}}$ | 1.0 | Insensitive to additive/multiplicative bias; inflated by strong seasonality or many zero-zero pairs. |
| **RMSE** | $\sqrt{\frac{1}{N}\sum (P_i - O_i)^2}$ | 0.0 | Dominated by extreme outliers; unit-dependent (report units, e.g., mm/day). |
| **MAE** | $\frac{1}{N}\sum |P_i - O_i|$ | 0.0 | More robust to heavy-tail extremes than RMSE; still hides error direction. |
| **Bias** | $\frac{1}{N}\sum (P_i - O_i)$ | 0.0 | Positive and negative errors cancel out; never report alone. |
| **PBIAS (%)** | $100 \times \frac{\sum (P_i - O_i)}{\sum O_i}$ | 0% | Unstable when $\sum O_i \approx 0$ (arid regions / dry seasons). |
| **NSE** | $1 - \frac{\sum (P_i - O_i)^2}{\sum (O_i - \bar{O})^2}$ | 1.0 | Sensitive to high-flow/heavy-rain peaks; benchmark is $\bar{O}$. |
| **KGE (2009/2012)** | $1 - \sqrt{(r-1)^2 + (\alpha-1)^2 + (\beta-1)^2}$ | 1.0 | Decomposes correlation ($r$), variability ratio ($\alpha = \sigma_P/\sigma_O$ or $\gamma = CV_P/CV_O$ in KGE'12), and bias ratio ($\beta = \mu_P/\mu_O$). Always state whether 2009 ($\alpha$) or 2012 ($\gamma$) variant is used. |

## Categorical (Detection) Metrics
Define a **rain/no-rain threshold** explicitly (typically `0.1 mm/day` or `1.0 mm/day` for satellite products; never omit it):
- **Hits ($H$)**: $O \ge \tau$ and $P \ge \tau$
- **False Alarms ($F$)**: $O < \tau$ and $P \ge \tau$
- **Misses ($M$)**: $O \ge \tau$ and $P < \tau$
- **POD** = $H / (H + M)$; **FAR** = $F / (H + F)$; **CSI** = $H / (H + M + F)$; **FBI** = $(H + F) / (H + M)$.

## Scientific Constraints
- Always report sample size $N$ after pairwise NaN removal.
- Distinguish **all-day** vs. **wet-day-only** ($O \ge \tau$) statistics; zero-inflated daily rainfall dramatically inflates CC and depresses RMSE.
- Never compare metrics computed at different spatial or temporal aggregations without noting scale mismatch (point-to-pixel representativeness error).
