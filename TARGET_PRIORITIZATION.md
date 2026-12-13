# How S19 ranks targets

S18 retains human STRING associations at the requested confidence cutoff. The archived case used 700 on the API request scale (0.700 in the response). STRING scores express confidence in the evidence for an association. S19 asks which proteins occupy central positions among the retained associations, so each edge counts once in the topology calculations. This also avoids treating a high confidence value as a long path between proteins. [STRING score definitions](https://string-db.org/cgi/info)

## Composite score and selection

S19 uses the largest connected component of the undirected network. Within that component it rescales each metric to the interval [0, 1] by subtracting its minimum and dividing by its range. A constant metric receives 1 for every node and contributes nothing to differences in rank.

| Metric | Coefficient | Contribution to the ranking |
| --- | ---: | --- |
| Degree (DC) | 0.30 | Number of direct neighbours relative to component size |
| Betweenness (BC) | 0.20 | Fraction of shortest paths passing through the protein |
| Closeness (CC) | 0.15 | Proximity to other proteins by shortest paths |
| Eigenvector centrality (EC) | 0.15 | Connections to neighbours that themselves have high centrality |
| Core number (KC) | 0.20 | Membership in successively denser network cores |

The score is the sum of each normalized metric multiplied by its coefficient. These author-selected heuristic coefficients give the largest contribution to direct connectivity while including brokerage, reach and core membership. They have no fitted biological or clinical interpretation. The five coefficients can be supplied with `--metric-weights DC BC CC EC KC` and must sum to one.

1. Method A forms a shortlist of the top 10% by composite score, rounding up, with a minimum of 15 candidates when the component is large enough. The fraction limits follow-up workload. The floor avoids very short initial lists in small networks.
2. Method C counts how many metrics place each protein in their top 20%, rounding up. Requiring three of five metrics gives a majority rule and reduces reliance on a single kind of centrality.
3. The final list is A ∩ C. Method B, the mean composite score plus one standard deviation, is reported as a separate comparator. These are configurable prioritization choices. In the archived component of 435 nodes, the top 10% yielded 44 candidates and all 44 also passed C.

## Checks on the archived score-700 network

Each row changes one setting and keeps the original edges and remaining S19 settings fixed. Overlap counts gene identities shared with the archived 44.

| Setting | Selected | Overlap |
| --- | ---: | ---: |
| Archived defaults | 44 | 44 |
| Five equal coefficients of 0.20 | 44 | 44 |
| Composite shortlist of 8% | 35 | 35 |
| Composite shortlist of 12% | 53 | 44 |
| Require four qualifying metrics | 44 | 44 |

Run each command in a separate working directory containing the archived edge workbook, using the script from the package. The parameters worksheet records the weights, fractions and consensus threshold.

```sh
python /path/to/NP-Agent/S19.select_core_genes.py --input S18.STRING-PPI-score700.xlsx --no-cytoscape
python /path/to/NP-Agent/S19.select_core_genes.py --input S18.STRING-PPI-score700.xlsx --metric-weights .2 .2 .2 .2 .2 --no-cytoscape
```

## 中文说明

S19 在 STRING 高置信网络的最大连通分量内计算五项无权中心性。STRING 评分衡量关联证据的可信度，用于筛边。保留下来的每条边计作一个连接。五项指标分别进行最小–最大归一化，再以度 0.30、介数 0.20、接近中心性 0.15、特征向量中心性 0.15、核数 0.20 加权求和。这是研究者为优先考察直接连接、同时考虑桥接作用及网络核心位置而设置的经验方案，系数未通过实验结局拟合。

最终名单取两项规则的交集：综合得分前 10%（向上取整，候选下限为 15，至多取整个分量），且至少三项指标各自进入前 20%。均值加一个标准差作为单独的比较规则。归档网络改用等权后，44 个靶点逐一相同。仅将综合排名比例改为 8% 或 12% 时，分别得到 35 或 53 个靶点，说明最终名单对候选比例更敏感。
