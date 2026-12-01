BEGIN IMMEDIATE;

INSERT INTO entities (id, entity_type, name, year_start, primary_domain_code, source_url, citation_text, is_tech_tree_node)
VALUES
('lit_newell_shaw_simon_1957_empirical', 'literature', 'Empirical Explorations of the Logic Theory Machine', 1957, '02.04', 'https://doi.org/10.1145/1455567.1455605', 'Newell、Shaw 与 Simon（1957），Western Joint Computer Conference，218–230。', 0),
('lit_shortliffe_buchanan_1975_cf', 'literature', 'A Model of Inexact Reasoning in Medicine', 1975, '02.02.01', 'https://www.shortliffe.net/Buchanan-Shortliffe-1984/Chapter-11.pdf', 'Shortliffe 与 Buchanan（1975），Mathematical Biosciences 23(3–4)，351–379，作者在 1984 年文集中重印。', 0),
('lit_yu_1979_mycin_blinded', 'literature', 'Antimicrobial Selection by a Computer: A Blinded Evaluation by Infectious Diseases Experts', 1979, '02.02.01', 'https://jamanetwork.com/journals/jama/article-abstract/366606', 'Yu 等（1979），JAMA 242(12)，1279–1282。', 0)
ON CONFLICT(id) DO UPDATE SET source_url=excluded.source_url, citation_text=excluded.citation_text;

UPDATE entities SET source_url = 'https://web.stanford.edu/class/linguist289/robinson65.pdf' WHERE id = 'lit_robinson_1965';

UPDATE entities SET source_url = 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf' WHERE id = 'lit_hart_1968_astar';

UPDATE entities SET source_url = 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/strips.pdf' WHERE id = 'lit_fikes_1971_strips';

INSERT INTO evidence_records (id,name,measurement_target,baseline_comparison,application_scope,source_citation,value_text,status)
VALUES
('ev_symbolic_dartmouth', '1955 年提案与 1956 年研究计划', '提案提出的研究假设及安排', '研究假设，无对照实验', '1955 年 8 月 31 日的提案及拟于 1956 年开展的暑期研究', '提案首页及开头研究假设', '以可精确描述、可模拟的智能活动为研究出发点', 'verified'),
('ev_symbolic_lt_design', '1956 年逻辑理论机的程序设计', 'Newell 与 Simon 描述的逻辑理论机', '命题逻辑证明任务，无跨系统对照', '以符号表达式、规则和既有定理为输入', 'Newell 与 Simon（1956），论文摘要与程序描述', '用启发式选择证明步骤', 'verified'),
('ev_symbolic_lt_tests', '1957 年逻辑理论机的经验研究', 'Newell、Shaw 与 Simon 对启发式证明过程的经验研究', '在程序的命题逻辑证明任务中考察启发式', '《数学原理》的命题逻辑材料，结果适用于论文所述任务', 'Newell、Shaw 与 Simon（1957），论文摘要及正文', '对不同证明尝试和启发式作经验考察', 'verified'),
('ev_symbolic_resolution', '归结与最一般合一', 'Robinson 的一阶子句推理规则及合一算法', '形式定理，条件是按论文定义的子句与推导', '获得矛盾时可完成反驳；搜索开销依赖具体实例与策略', 'Robinson（1965），§5.8、合一定理与归结定理', '为一阶逻辑给出反驳完备的机械推导规则', 'verified'),
('ev_symbolic_astar', 'A* 的最低代价路径保证', 'Hart、Nilsson 与 Raphael 对启发式图搜索的分析', 'g 是已知路径代价，h 为剩余代价的下界', '适用于论文给定的图和条件；本页路径数据为教学设定', 'Hart、Nilsson 与 Raphael（1968），§II An Admissible Searching Algorithm', '按 g+h 排序并在文中条件下找到最小代价路径', 'verified'),
('ev_symbolic_strips', 'STRIPS 的前提、增加表和删除表', 'Fikes 与 Nilsson 的动作模式与世界模型更新', '动作执行前后的符号状态', '论文第 3 节的动作表示；本页仓库为教学设定', 'Fikes 与 Nilsson（1971），§3，QA3.5 验证与 push(k,m,n) 示例', '在满足前提后，按动作效果更新世界模型', 'verified'),
('ev_symbolic_mycin_rules', 'MYCIN 规则与确定性因子', 'Shortliffe 与 Buchanan 的不精确推理模型', '系统定义的信念增减量，无通用临床概率口径', '适用于论文描述的咨询系统与规则表达', 'Shortliffe 与 Buchanan（1975），收录于作者书章第 11 章', '用确定性因子表达对假设的支持程度', 'verified'),
('ev_symbolic_mycin_eval', 'MYCIN 方案可接受率 65%', '8 位独立专家评价 10 个脑膜炎测试病例的方案', '与 9 位人类处方者比较，其中 5 位教师专家各为 42.5%–62.5%', '病例评审中的方案可接受率。样本为 10 个测试病例', 'Yu 等（1979），JAMA 242(12)，摘要', 'MYCIN 方案可接受率 65%', 'verified'),
('ev_symbolic_r1', 'R1 配置 VAX‑11/780 系统', 'McDermott 对 R1 工业配置系统的描述', '给定订单与部件约束的配置任务', '适用于论文定义的 VAX 设备与配置知识', 'McDermott（1982），摘要与系统描述', '以匹配适用规则作为主要解题方式', 'verified')
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, measurement_target=excluded.measurement_target,
    baseline_comparison=excluded.baseline_comparison, application_scope=excluded.application_scope,
    source_citation=excluded.source_citation, value_text=excluded.value_text, status=excluded.status;

INSERT OR IGNORE INTO entity_evidence_links (entity_id,evidence_id) VALUES
('concept_dartmouth_proposal_1955', 'ev_symbolic_dartmouth'),
('sys_logic_theorist_1956', 'ev_symbolic_lt_design'),
('sys_logic_theorist_1956', 'ev_symbolic_lt_tests'),
('algo_resolution_1965', 'ev_symbolic_resolution'),
('algo_astar_1968', 'ev_symbolic_astar'),
('algo_strips_1971', 'ev_symbolic_strips'),
('sys_mycin_1976', 'ev_symbolic_mycin_rules'),
('sys_mycin_1976', 'ev_symbolic_mycin_eval'),
('sys_r1_xcon_1982', 'ev_symbolic_r1');

INSERT OR IGNORE INTO entity_relations (id,source_id,target_id,relation_type,is_tech_tree_edge) VALUES
 ('rel_prop_symbolic_lt_empirical','sys_logic_theorist_1956','lit_newell_shaw_simon_1957_empirical','proposed_in',0),
 ('rel_prop_symbolic_mycin_cf','sys_mycin_1976','lit_shortliffe_buchanan_1975_cf','proposed_in',0),
 ('rel_prop_symbolic_mycin_eval','sys_mycin_1976','lit_yu_1979_mycin_blinded','proposed_in',0);

UPDATE entity_relations
SET relation_type='contrasts_with', is_tech_tree_edge=1, edge_title='同一时期的研究议程与证明程序',
    problem_transition='1955 年提案提出可模拟智能活动的研究议程。1956 年正式发表的 LT 论文给出一个可执行的证明问题，两份材料分别支持研究计划与技术设计。', narrative_md='报告材料支持把它们放在同一时期阅读。现场演示的机器、日期与运行情况需要单独史料。'
WHERE id='rel_dartmouth_to_lt';

UPDATE entity_relations
SET relation_type='contrasts_with', is_tech_tree_edge=1, edge_title='逻辑理论机与归结：怎样选证明，怎样执行推导',
    problem_transition='LT 依赖启发式挑选值得尝试的命题证明。Robinson 给出适于一阶逻辑的统一推导程序。', narrative_md='两项工作分别揭示分支怎么选、推理步骤怎么机械化。归结的完备性保证不消除子句选择和推导开销。'
WHERE id='rel_lt_to_resolution';

UPDATE entity_relations
SET source_id='algo_strips_1971', target_id='algo_resolution_1965',
    relation_type='depends_on', is_tech_tree_edge=1, edge_title='STRIPS：在动作规划中调用定理证明',
    problem_transition='Fikes 和 Nilsson 的规划器在多个世界模型中搜索动作，用归结证明器 QA3.5 检验目标和前置条件。', narrative_md='原论文把推理和状态更新明确分开。STRIPS→归结的箭头表示此处的依赖方向。'
WHERE id='rel_res_to_strips';

UPDATE entity_relations
SET relation_type='contrasts_with', is_tech_tree_edge=1, edge_title='A* 与 STRIPS：给路径排优先级，给动作写前提与效果',
    problem_transition='A* 在给定状态图上排序待扩展节点。STRIPS 用动作前提和增删表构造状态变化，并在状态间搜计划。', narrative_md='对照说明两种方法的输入和输出。具体机器人系统怎样组合这些部件需要系统级材料。'
WHERE id='rel_astar_to_strips';

UPDATE entity_relations
SET relation_type='contrasts_with', is_tech_tree_edge=1, edge_title='归结与 MYCIN：形式证明与领域咨询',
    problem_transition='归结检验符号前提能否推出结论。MYCIN 用带确定性因子的规则表达领域判断的证据强度。', narrative_md='这条关系是任务和证据口径的对照，两个系统分别由独立来源描述。'
WHERE id='rel_res_to_mycin';

UPDATE entity_relations
SET relation_type='contrasts_with', is_tech_tree_edge=1, edge_title='MYCIN 与 R1：咨询判断与工业配置',
    problem_transition='MYCIN 使用面向咨询问题的领域规则；R1 用配置知识和约束把订单扩成可交付的 VAX 系统。', narrative_md='比较对象是规则承担的任务。JAMA 的评审结果与 R1 的工程配置目标分别提供证据。'
WHERE id='rel_mycin_to_r1';

INSERT OR IGNORE INTO relation_evidence_links (relation_id,evidence_id) VALUES
('rel_dartmouth_to_lt', 'ev_symbolic_dartmouth'),
('rel_dartmouth_to_lt', 'ev_symbolic_lt_design'),
('rel_lt_to_resolution', 'ev_symbolic_lt_tests'),
('rel_lt_to_resolution', 'ev_symbolic_resolution'),
('rel_res_to_strips', 'ev_symbolic_resolution'),
('rel_res_to_strips', 'ev_symbolic_strips'),
('rel_astar_to_strips', 'ev_symbolic_astar'),
('rel_astar_to_strips', 'ev_symbolic_strips'),
('rel_res_to_mycin', 'ev_symbolic_resolution'),
('rel_res_to_mycin', 'ev_symbolic_mycin_rules'),
('rel_mycin_to_r1', 'ev_symbolic_mycin_eval'),
('rel_mycin_to_r1', 'ev_symbolic_r1');

-- Insert the chapter once, or replace only this chapter when updating.
WITH article(draft) AS (VALUES (json('{
  "id": "ch_symbolic_reasoning_planning_depth",
  "era": "1955—1982 · 符号推理、搜索与规划",
  "title": "从找证明到制定计划：机器在搜索什么？",
  "paragraphs": [
    {
      "id": "question",
      "text": "<strong>从一条送货指令开始</strong>　设想一台仓库机器人，任务是把箱子送到交付区。机器要先知道东门是否可通行，再决定绕哪条路，还要保证没钥匙就不能开门、没拿箱子就不能送达。三个问题看起来都要「推理」，搜索的对象却各异：第一项找能支持结论的推导，第二项找代价更低的路径，第三项找能改变世界状态的一串动作。1950 年代到 1980 年代初的几条研究线，正是在这些不同目标下逐渐分开。"
    },
    {
      "id": "dartmouth",
      "text": "<strong>1955—1956｜先把智能活动写成可执行的问题。</strong> 1955 年 8 月，McCarthy、Minsky、Rochester 和 Shannon 提交次年夏季研究提案。他们把学习和其他智能活动能够被足够精确地描述、从而可由机器模拟，当成项目的研究出发点。提案同时讨论语言、神经网络、计算规模、自我改进等议题。那时的问题是能不能把某项智力活动拆成机器可以执行的步骤，以及机器的计算能力是否足以跑完。数学证明具备明确的书面规则和可核对的结果，很适合做这个实验。[证据：ev_symbolic_dartmouth]"
    },
    {
      "id": "logic-theory-machine",
      "text": "<strong>1956—1957｜逻辑理论机怎样找证明。</strong> Newell 与 Simon 在 1956 年发表程序设计，Newell、Shaw 与 Simon 于 1957 年发表经验研究。程序以《数学原理》的命题逻辑材料为对象。在已知公理和定理之间，机器要选哪些表达式值得尝试，怎样替换变量，是否能把目标改写成一个更容易证明的子目标。这些选择先后打开不同分支。挑选看起来相关的定理，可以节约尝试的次数，但同一个挑选规则在另一组问题上也可能把证明带进死路。把「能合法推出」和「先试哪一步」分开，是这个案例留下的问题。项目报告和实验报告有各自的时间与范围，可以分别查证。[证据：ev_symbolic_lt_design] [证据：ev_symbolic_lt_tests]"
    },
    {
      "id": "resolution",
      "text": "<strong>1965｜Robinson 把推导动作做成可机械执行的规则。</strong> 如果要证「机器人可经过东门」，可以把已知条件连同结论的否定交给机器。用教学符号表示，已知「东门可通行」，另有规则「不可通行，或可经过」，两式消去互补的「可通行」就得到「可经过」。再与假设的「不可经过」消去，得到空子句，说明前提与否定结论无法同时成立。Robinson 把这类操作扩展到一阶逻辑，遇到「门 x 可通行」与「东门可通行」一类表达时，用合一为变量找合适的替换。论文给出反驳完备性的理论保证。这个保证针对有矛盾的输入，机器仍需要决定先选哪些子句，额外的推导可能耗尽时间。[证据：ev_symbolic_resolution]"
    },
    {
      "id": "astar",
      "text": "<strong>1968｜找路线时，机器需要给候选路径定价。</strong> 仓库中可以从起点经东门到交付区，或经西门绕行。对已经到达的某一点，g 是目前花掉的代价，h 是对剩余代价的估计，A* 先扩展 g+h 最低的候选。若东门第一步为 2、余下估计为 3，西门第一步为 1、余下估计为 5，那么东门虽走得略贵，却更值得优先检查。这条线研究怎样在条件满足时保住最低代价解。估计太弱时会多查许多分支，估得过高可以破坏最优性保证。下方小实验允许把 h 全设为 0，观察扩展顺序变化，同时核对最短路成本。[证据：ev_symbolic_astar]"
    },
    {
      "id": "strips",
      "text": "<strong>1971｜路线图还需要一套会改变状态的动作。</strong> Fikes 和 Nilsson 的 STRIPS 把问题写成初始世界模型、目标和动作。原论文用「把物体从 m 推到 n」举例。动作之前，机器人和物体必须在正确位置；执行后，旧位置被删去，新位置被加入。论文让证明器判断某个目标或动作前提是否能从当前世界模型推出，再在世界模型之间搜索行动序列。原论文实际调用归结证明器 QA3.5 检验目标和子目标，又借用了 GPS 的思路，优先尝试能缩小当前状态与目标差异的动作。这里有两种方法合用的记录：先用证明检查条件，再靠动作改变状态。回到仓库，找路时可以假设东门已开，规划时则要把「开门需要钥匙」也写进动作。动作、物体和目标增多，状态空间依然可能膨胀。[证据：ev_symbolic_strips]"
    },
    {
      "id": "mycin",
      "text": "<strong>1970 年代｜规则能支持判断，也会遇到证据不完整。</strong> MYCIN 把领域知识写成带条件的规则。给定一个候选判断，系统可以追问它需要哪些事实，再检查已有资料是否支持这些条件。Shortliffe 和 Buchanan 在 1975 年讨论确定性因子，让规则表达不同强度的支持。这个量来自该系统的推理定义，读者不能把它当作患者真实概率。1979 年的论文用 10 个测试病例，比较 MYCIN 与 9 位人类处方者的方案，由 8 位独立专家评价。MYCIN 的方案可接受率为 65%。该结果衡量评审对这些方案的接受程度，案例范围和指标与临床部署、患者结局不同。[证据：ev_symbolic_mycin_rules] [证据：ev_symbolic_mycin_eval]"
    },
    {
      "id": "r1",
      "text": "<strong>1982｜规则在工业系统里怎样承担成本。</strong> McDermott 发表 R1 的系统论文，问题是怎样把用户订单变成符合兼容性和配置约束的 VAX‑11/780 电脑系统。R1 把知识放进适配具体配置阶段的规则，让系统在当前状态下匹配适用规则。MYCIN 与 R1 都需要领域知识，但两者的输出、评测和维护压力不同：咨询看给定信息能支持怎样的建议，配置看部件能否按约束组成可交付系统。增加例外规则可以让系统处理更多订单，同时也增加冲突检查和后续维护的工作。[证据：ev_symbolic_r1]"
    },
    {
      "id": "exercise",
      "text": "<strong>动手｜在同一个仓库里，分开算一条路、试一串动作。</strong> 路径演示给定了可通行的路线，调节估计方式，看哪些节点被展开。动作演示让东门起初关闭，先试着直接交付，再自己补齐缺失的前提。两种模式使用同一个场景，离线计算按下每一步后的结果。"
    },
    {
      "id": "takeaways",
      "text": "<strong>回到开头的三个问题。</strong> 要证明某条结论，先核对前提和推导规则。要找一条便宜的路，检查状态、距离与估计。要让机器人把箱子送到，必须把门、钥匙和物体状态纳入动作模型。遇到需要专家判断的问题，还要交代规则依据和结果怎样评测。这几十年留下的是一组在不同任务上配合使用的工具。后续读 SAT 求解、机器人规划或知识系统时，可以继续沿着「事实怎样表示、搜索怎样组织、答案怎样验证」这三个问题检查新方法。"
    }
  ],
  "linked_nodes": [
    {
      "id": "concept_dartmouth_proposal_1955",
      "name": "1955 年达特茅斯提案"
    },
    {
      "id": "sys_logic_theorist_1956",
      "name": "逻辑理论机"
    },
    {
      "id": "algo_resolution_1965",
      "name": "归结原理"
    },
    {
      "id": "algo_astar_1968",
      "name": "A* 启发式搜索"
    },
    {
      "id": "algo_strips_1971",
      "name": "STRIPS 自动规划"
    },
    {
      "id": "sys_mycin_1976",
      "name": "MYCIN"
    },
    {
      "id": "sys_r1_xcon_1982",
      "name": "R1 / XCON"
    }
  ],
  "presentation": {
    "entry_points": {
      "concept_dartmouth_proposal_1955": "dartmouth",
      "sys_logic_theorist_1956": "logic-theory-machine",
      "algo_resolution_1965": "resolution",
      "algo_astar_1968": "astar",
      "algo_strips_1971": "strips",
      "sys_mycin_1976": "mycin",
      "sys_r1_xcon_1982": "r1",
      "rel_dartmouth_to_lt": "logic-theory-machine",
      "rel_lt_to_resolution": "resolution",
      "rel_res_to_strips": "strips",
      "rel_astar_to_strips": "strips",
      "rel_res_to_mycin": "mycin",
      "rel_mycin_to_r1": "r1"
    },
    "entry_labels": {
      "concept_dartmouth_proposal_1955": "读长文：1955 年达特茅斯提案 ↗",
      "sys_logic_theorist_1956": "读长文：逻辑理论机 ↗",
      "algo_resolution_1965": "读长文：归结原理 ↗",
      "algo_astar_1968": "读长文：A* 启发式搜索 ↗",
      "algo_strips_1971": "读长文：STRIPS 自动规划 ↗",
      "sys_mycin_1976": "读长文：MYCIN ↗",
      "sys_r1_xcon_1982": "读长文：R1 / XCON ↗",
      "rel_dartmouth_to_lt": "读长文：从提案到逻辑理论机 ↗",
      "rel_lt_to_resolution": "读长文：从证明搜索到统一推导步骤 ↗",
      "rel_res_to_strips": "读长文：归结与 STRIPS 怎样配合 ↗",
      "rel_astar_to_strips": "读长文：A* 找路与 STRIPS 规划的分工 ↗",
      "rel_res_to_mycin": "读长文：从逻辑蕴含到带证据强度的判断 ↗",
      "rel_mycin_to_r1": "读长文：咨询规则与工业配置规则 ↗"
    },
    "evidence_literature": {
      "ev_symbolic_dartmouth": "lit_mccarthy_1955_dartmouth",
      "ev_symbolic_lt_design": "lit_newell_simon_1956_lt",
      "ev_symbolic_lt_tests": "lit_newell_shaw_simon_1957_empirical",
      "ev_symbolic_resolution": "lit_robinson_1965",
      "ev_symbolic_astar": "lit_hart_1968_astar",
      "ev_symbolic_strips": "lit_fikes_1971_strips",
      "ev_symbolic_mycin_rules": "lit_shortliffe_buchanan_1975_cf",
      "ev_symbolic_mycin_eval": "lit_yu_1979_mycin_blinded",
      "ev_symbolic_r1": "lit_mcdermott_1982"
    },
    "symbolic_workshop": {
      "section_id": "exercise",
      "routing": {
        "start": "起点",
        "goal": "交付区",
        "heuristic": {
          "起点": 4,
          "东门": 3,
          "西门": 5,
          "交付区": 0
        },
        "edges": [
          [
            "起点",
            "东门",
            2
          ],
          [
            "东门",
            "交付区",
            3
          ],
          [
            "起点",
            "西门",
            1
          ],
          [
            "西门",
            "交付区",
            8
          ]
        ]
      },
      "planning": {
        "initial": [
          "在起点",
          "东门关闭",
          "空手",
          "箱子在起点",
          "持有钥匙"
        ],
        "goal": "箱子已送达",
        "actions": [
          {
            "name": "打开东门",
            "pre": [
              "在起点",
              "持有钥匙",
              "东门关闭"
            ],
            "add": [
              "东门已打开"
            ],
            "remove": [
              "东门关闭"
            ]
          },
          {
            "name": "拿起箱子",
            "pre": [
              "在起点",
              "空手",
              "箱子在起点"
            ],
            "add": [
              "拿着箱子"
            ],
            "remove": [
              "空手",
              "箱子在起点"
            ]
          },
          {
            "name": "穿过东门并交付",
            "pre": [
              "在起点",
              "东门已打开",
              "拿着箱子"
            ],
            "add": [
              "在交付区",
              "箱子已送达",
              "空手"
            ],
            "remove": [
              "在起点",
              "拿着箱子"
            ]
          }
        ]
      }
    }
  }
}'))), destination AS (
    SELECT coalesce(
        (SELECT '$.chapters[' || entry.key || ']'
         FROM json_each(planets.story_json,'$.chapters') AS entry
         WHERE json_extract(entry.value,'$.id')='ch_symbolic_reasoning_planning_depth'),
        '$.chapters[0]'
    ) AS path,
    EXISTS (SELECT 1 FROM json_each(planets.story_json,'$.chapters') AS entry
            WHERE json_extract(entry.value,'$.id')='ch_symbolic_reasoning_planning_depth') AS present
    FROM planets WHERE id='p1_origins_symbolic'
)
UPDATE planets
SET story_json =
  CASE WHEN (SELECT present FROM destination)
  THEN json_set(story_json,(SELECT path FROM destination),json((SELECT draft FROM article)))
  ELSE json_insert(story_json,'$.chapters[#]',json((SELECT draft FROM article)))
  END
WHERE id='p1_origins_symbolic';

COMMIT;
