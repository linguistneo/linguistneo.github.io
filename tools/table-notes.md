## Distribution tables

Open the [MUHSIC sample](/assets/data/muhsic.csv), select **Statistics → Explore → Descriptive statistics** and put `f1_50` under **Measurements**. Run once with no split, then split by `phoneme`. Use **Advanced** to request the normality checks and a Q–Q plot. The five split counts should total 757. A pooled shape can reflect the mixture of categories.

Write $x_{(1)},\ldots,x_{(n)}$ for sorted measurements and $m_r=n^{-1}\sum_i(x_i-\bar x)^r$ for their central moments. The sample SD is $s=\sqrt{nm_2/(n-1)}$.

| Column | Calculation and interpretation |
|---|---|
| Mean lower, Mean upper | $\bar x\pm t_{1-\alpha/2,n-1}s/\sqrt n$. The bounds describe uncertainty about the mean. The SD describes spread across tokens. |
| Geometric, Harmonic | $\exp(n^{-1}\sum\log x_i)$ and $n/\sum(1/x_i)$. Both require positive values. Check zeros before comparing them. |
| CV % | $100s/\lvert\bar x\rvert$. Near zero means make the ratio unstable. Use it on a meaningful ratio scale. |
| Q1, Median, Q3 | Interpolate between the adjacent order statistics at $1+(n-1)p$, for $p=0.25,0.5,0.75$. Subtract Q1 from Q3 for the IQR. |
| Trimmed, Winsorized | Set $g=\lfloor n\gamma\rfloor$. Average the middle $n-2g$ values for the trimmed mean. For the winsorized mean, clip all $n$ values to $[x_{(g+1)},x_{(n-g)}]$ before averaging. |
| MAD | $\operatorname{median}\lvert x_i-\operatorname{median}(x)\rvert$. Normal scaling divides by $\Phi^{-1}(0.75)$, approximately 0.67449. |
| Skewness | With $g_1=m_3/m_2^{3/2}$, the adjusted coefficient is $\sqrt{n(n-1)}g_1/(n-2)$. A positive value suggests a longer upper tail. |
| Excess kurtosis | With $g_2=m_4/m_2^2-3$, the adjusted value is $(n-1)[(n+1)g_2+6]/[(n-2)(n-3)]$. Its normal reference is zero. |

## Normality checks

For the sorted values set $u_i=\Phi((x_{(i)}-\bar x)/s)$. Inspect the [Q–Q plot](/lingsheets/documentation/graphing/graphs/normal-q-q/) alongside the table. Each test uses a different feature of the distribution.

**Shapiro–Wilk** uses weights based on ordered normal scores. LingSheets uses the Royston approximation for 4 to 5,000 observations and the exact three-value case. A small W indicates departure from normality.

$$
W=\frac{\left(\sum_{i=1}^{\lfloor n/2\rfloor}a_i(x_{(n+1-i)}-x_{(i)})\right)^2}{\sum_i(x_i-\bar x)^2}
$$

**Lilliefors** compares the empirical distribution with a normal fitted to the same observations. Look for the largest vertical gap just before or after a step. The fitted parameters matter for the reference probability. At least five values are required.

$$
D=\max_{1\le i\le n}\left\{\frac{i}{n}-u_i,\ u_i-\frac{i-1}{n}\right\}
$$

**Anderson–Darling** gives more weight to discrepancies in the tails. From eight observations the table reports the statistic below and an approximate probability with a sample-size correction using $A^2(1+0.75/n+2.25/n^2)$.

$$
A^2=-n-\frac{1}{n}\sum_{i=1}^n(2i-1)\left[\log u_i+\log(1-u_{n+1-i})\right]
$$

**Jarque–Bera** combines the unadjusted moment coefficients defined above. Squaring the values removes the signs. Use the skewness column or the plot to locate the long tail. From eight observations the test uses a chi-square reference with two degrees of freedom.

$$
JB=\frac{n}{6}\left(g_1^2+\frac{g_2^2}{4}\right)
$$

## Estimates and equivalence

Filter the sample to IH and IY. In [Independent samples t test](/lingsheets/documentation/statistics/methods/independent-samples-t-test/), compare `f1_50` by `phoneme`. Under **Advanced** choose Welch, a zero null difference and a two-sided confidence level of 95%. Check that IH is first. With all stress levels retained, the difference is about 10.42 Hz. Swapping the groups changes the signs of the estimate and t statistic.

The **Difference** column subtracts the specified null from the signed sample contrast. Call the result $\delta$. The usual interval is $\delta\pm t_{1-\alpha/2,\nu}SE$. For pooled variance, use

$$
s_p^2=\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2},\qquad SE=s_p\sqrt{1/n_1+1/n_2}.
$$

The standardized columns use $d=\delta/s_p$ for this comparison and $g=J(\nu_p)d$, where $\nu_p=n_1+n_2-2$. Welch inference uses its own degrees of freedom for t. The Hedges correction for a pooled standardized effect uses the pooled degrees of freedom.

$$
J(v)=\frac{\Gamma(v/2)}{\sqrt{v/2}\,\Gamma((v-1)/2)}
$$

**TOST p** appears for a positive equivalence margin $M$ in the outcome units. Choose it on scientific grounds before inspecting the estimate. Write $S_\nu$ for the upper tail probability of a t variate. Both one-sided tests must pass at the chosen level to conclude equivalence.

$$
p_{\rm TOST}=\max\left\{S_\nu\left(\frac{\delta+M}{SE}\right),S_\nu\left(\frac{M-\delta}{SE}\right)\right\}
$$

A large ordinary p-value can occur when a confidence interval is too wide to decide equivalence. For a 5% TOST, compare a 90% two-sided interval with the two margins. The confidence setting for the displayed interval is independent. See [test settings](/lingsheets/documentation/statistics/settings/) for the optional Bayes factor.

## Variance and fitted contrasts

For the [Welch one-way analysis](/lingsheets/documentation/statistics/methods/welch-anova/), choose `f1_50` as the response and `phoneme` as the factor. Clear both filters from the two-group example. Check for five levels, then read the numerator and denominator degrees of freedom. For $k$ levels define $w_j=n_j/s_j^2$, $W=\sum_j w_j$ and $\bar x_w=\sum_jw_j\bar x_j/W$. A zero group variance makes its weight undefined.

$$
B=\sum_{j=1}^k\frac{(1-w_j/W)^2}{n_j-1},\qquad \nu_1=k-1,\qquad \nu_2=\frac{k^2-1}{3B}
$$

$$
F_W=\frac{\sum_jw_j(\bar x_j-\bar x_w)^2/(k-1)}{1+2(k-2)B/(k^2-1)}
$$

In an ordinary fixed-effects ANOVA, compare an appropriate reduced design with the fuller design on identical complete rows. For the tested term, subtract the full residual sum of squares from the reduced residual sum of squares and divide by the rank increase. Divide that mean square by the error mean square. In Type I tests the reduced design includes the preceding terms. The [model settings](/lingsheets/documentation/statistics/classical/) distinguish Types II and III.

For an estimated marginal mean let $l_i$ be the fitted design row averaged over the requested factor levels at the specified covariate values. For two levels use $c=l_i-l_j$. The difference and its uncertainty are

$$
\hat d=c^T\hat\beta,\qquad SE(\hat d)=\sqrt{c^T\widehat{\operatorname{Cov}}(\hat\beta)c}.
$$

The off-diagonal covariance matters because both means come from one fit. Compare the joint F test with the explicitly selected [pairwise comparisons](/lingsheets/documentation/statistics/comparisons/).

In a repeated design use the covariance $S$ of $q$ orthonormal within-subject contrasts. Mauchly's W compares the geometric and arithmetic means of its eigenvalues. Greenhouse–Geisser estimates the correction to both degrees of freedom. The lower bound is $1/q$. The reported F ratio stays unchanged.

$$
W=\frac{\det S}{(\operatorname{tr}S/q)^q},\qquad
\epsilon_{GG}=\frac{(\operatorname{tr}S)^2}{q\operatorname{tr}(S^2)}
$$

For multiple outcomes let $\lambda_j$ be the nonzero roots of $E^{-1}H$ for error matrix $E$ and hypothesis matrix $H$. Pillai's trace is $\sum_j\lambda_j/(1+\lambda_j)$, Wilks' lambda is $\prod_j(1+\lambda_j)^{-1}$, the Hotelling–Lawley trace is $\sum_j\lambda_j$, and Roy's statistic is the largest root. Check the response set, rank and residual degrees of freedom before reading each approximate probability.

## Bootstrap intervals

Read the observed estimate, interval endpoints, valid count, attempted count and seed together. For percentile intervals use the empirical quantiles at the two requested tails. The **BCa** option shifts the two cutoffs separately. Let $B$ count finite replicates. With $L$ estimates below the observation and $T$ equal to it, set $r=(L+T/2)/B$. Clip it to $[0.5/B,1-0.5/B]$ and set $z_0=\Phi^{-1}(r)$.

For delete-one estimates $\theta_{(-i)}$ let $d_i=\overline{\theta}_{(-\cdot)}-\theta_{(-i)}$. For each original tail probability $u$ compute

$$
a=\frac{\sum_i d_i^3}{6(\sum_i d_i^2)^{3/2}},\qquad
v=z_0+\Phi^{-1}(u),\qquad
u'=\Phi\left(z_0+\frac{v}{1-av}\right).
$$

```
for each replicate with a recorded seed:
    sample units with replacement
    preserve all observations belonging to a sampled cluster
    compute the statistic, retaining finite values
if fewer than two estimates or fewer than 80% are valid:
    withhold the interval
otherwise:
    sort the estimates
    apply the BCa cutoffs when requested and defined
    interpolate at the lower and upper probabilities
```

The MUHSIC sample lacks speaker IDs. Use row resampling only to practice the controls here. In a speaker-based study, supply a real cluster identifier when resampling whole speakers.

## Contingency tables and agreement

Cross-tabulate `phoneme` by `stress`. In the first column of counts for IH, **none** occurs 193 times. The row total is 326, the column total is 297 and the overall count is 757. The row percentage is $100(193/326)$ and the column percentage is $100(193/297)$. Under independence the expectation is $326(297)/757$, about 127.90. The cell has more observations than expected under independence.

For observed count $O$, row total $r$, column total $c$ and sample size $N$, use $E=rc/N$. Compute the Pearson residual $R=(O-E)/\sqrt E$, the contribution $R^2$, and the adjusted residual $R/\sqrt{(1-r/N)(1-c/N)}$. Sparse expectations deserve a check against exact or fixed-margin Monte Carlo inference.

For a two-by-two table with rows $(a,b)$ and $(c,d)$, the first column is the event. Set $p_1=a/(a+b)$ and $p_2=c/(c+d)$. The risk difference is $p_1-p_2$, the risk ratio is $p_1/p_2$, and the odds ratio is $ad/(bc)$. When a cell is zero the program adds 0.5 to every cell for the two ratios. Keep the original counts for the difference.

For agreement choose matching ordinal categories on both rating columns. Let $w_{ij}$ denote a disagreement weight, with zero on the diagonal. Linear weighting uses $\lvert i-j\rvert/(k-1)$ and quadratic weighting squares this quantity. With observed proportions $p_{ij}$ and marginal proportions $p_{i+},p_{+j}$ the weighted kappa is

$$
\kappa_w=1-\frac{\sum_{ij}w_{ij}p_{ij}}{\sum_{ij}w_{ij}p_{i+}p_{+j}}.
$$

The denominator represents disagreement expected from the margins. When it vanishes, the ratio is undefined. Check the category order and the full table alongside the coefficient.
