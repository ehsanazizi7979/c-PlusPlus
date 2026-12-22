#!/usr/bin/env python3
"""Build the self-contained chapter page.

Reads the template parts in src/, the figures in assets/ch1..ch12/ and assets/appA/ and the
companion programs in demo/, then writes a single HTML file with every image and
every line of code embedded (no external requests).

    python3 src/build.py            ->  booch-chapters-1-12-companion.html
"""
import base64
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "booch-chapters-1-12-companion.html"

PARTS = [
    "chapter-01.template.html",   # head, styles, hero, rail
    "part2.html",                 # chapter 1: 1.1 - 1.3
    "part3.html",                 # chapter 1: 1.4 - 1.6
    "part4.html",                 # chapter 1: update-file demo, code, recap
    "part6.html",                 # chapter 2: divider, 2.1 - 2.2
    "part7.html",                 # chapter 2: 2.3 - 2.4, code, recap
    "part9.html",                 # chapter 3: divider, 3.1 - 3.2
    "part10.html",                # chapter 3: 3.3 - 3.4
    "part11.html",                # chapter 3: 3.5 - 3.6, code, recap
    "part12.html",                # chapter 4: divider, 4.1
    "part13.html",                # chapter 4: 4.2
    "part14.html",                # chapter 4: 4.3, code, recap
    "part15.html",                # chapter 5: divider, 5.1
    "part16.html",                # chapter 5: 5.2 - 5.6
    "part17.html",                # chapter 5: 5.7 - 5.10
    "part18.html",                # chapter 5: 5.11 - 5.14, code, recap
    "part19.html",                # chapter 6: divider, 6.1
    "part20.html",                # chapter 6: 6.2
    "part21.html",                # chapter 6: 6.3 overview, levels, products
    "part22.html",                # chapter 6: activities, code, recap
    "part23.html",                # chapter 7: divider, 7.1
    "part24.html",                # chapter 7: 7.2
    "part25.html",                # chapter 7: 7.3, 7.4
    "part26.html",                # chapter 7: 7.5
    "part27.html",                # chapter 7: 7.6, 7.7, 7.8
    "part28.html",                # chapter 7: 7.9, code, recap
    "part29.html",                # section III divider, chapter 8: divider, 8.1
    "part30.html",                # chapter 8: 8.1 use cases, 8.2 opening
    "part31.html",                # chapter 8: interfaces, deployment, decomposition
    "part32.html",                # chapter 8: 8.3, 8.4, code, recap
    "part33.html",                # chapter 9: divider, 9.1 requirements and actors
    "part34.html",                # chapter 9: use case specifications, demo 35
    "part35.html",                # chapter 9: 9.2 elaboration, demos 36
    "part36.html",                # chapter 9: 9.3 messages and plans, demos 37-38
    "part37.html",                # chapter 9: display, sensors, releases, subsystems
    "part38.html",                # chapter 9: 9.4, code, recap, glossary
    "part39.html",                # chapter 10: divider, 10.1 inception, demo 41
    "part40.html",                # chapter 10: blackboard framework, 13 KSs, 10.2, demos 42-43
    "part41.html",                # chapter 10: 10.3 blackboard objects (Figs 10-4..10-7)
    "part42.html",                # chapter 10: 10.3 knowledge sources and controller, demo 44
    "part43.html",                # chapter 10: integration, assumption mechanism, demo 45
    "part44.html",                # chapter 10: 10.4, demo 46, code
    "part45.html",                # chapter 10: recap, glossary
    "part46.html",                # chapter 11: divider, 11.1 requirements, demo 47
    "part47.html",                # chapter 11: boundary classes, sensor hierarchy, demo 48
    "part48.html",                # chapter 11: use cases, 11.2, demo 49
    "part49.html",                # chapter 11: derived measurements, keypad, demo 50
    "part50.html",                # chapter 11: 11.3 architecture, frame mechanism, demo 51
    "part51.html",                # chapter 11: 11.3 sensor, display and UI mechanisms
    "part52.html",                # chapter 11: 11.4, demo 52, code, recap
    "part53.html",                # chapter 12: divider, 12.1 inception, demo 53
    "part54.html",                # chapter 12: 12.2 elaboration, demos 54-55
    "part55.html",                # chapter 12: 12.3 UX and analysis model, demo 56
    "part56.html",                # chapter 12: 12.3 design model, demo 57
    "part57.html",                # chapter 12: 12.3 pages, demo 58
    "part58.html",                # chapter 12: 12.4 transition, code
    "part59.html",                # chapter 12: recap, glossary
    "part60.html",                # appendix A: divider, A.1 language evolution, demo 59
    "part61.html",                # appendix A: A.2 Smalltalk, demo 60
    "part62.html",                # appendix A: A.3 C++
    "part63.html",                # appendix A: A.4 Java, demo 61
    "part64.html",                # appendix A: code, recap, glossary
    "part65.html",                # appendix B: divider, B.1 the scheme, demo 62
    "part66.html",                # appendix B: B.2 chapters 1-6
    "part67.html",                # appendix B: B.3 chapters 7-12, demo 63
    "part68.html",                # appendix B: B.4 the matrix, demo 64, code, recap, glossary
    "part69.html",                # notes: divider, N.1 what a note looks like, demo 65
    "part70.html",                # notes: N.2 census, demo 66
    "part71.html",                # notes: N.3 holes, N.4 silences, code, recap, glossary
    "part72.html",                # glossary: divider, G.1 the form, demo 67
    "part73.html",                # glossary: G.2 the vocabulary counted, demo 68
    "part74.html",                # glossary: G.3 what it admits, code, recap
    "part75.html",                # bibliography: divider, C.1 the shelves, demo 69
    "part76.html",                # bibliography: C.2 entry forms, demo 70
    "part77.html",                # bibliography: C.3 the counts, code, recap
    "part78.html",                # index: divider, D.1 notation, demo 71
    "part79.html",                # index: D.2 density, demo 72
    "part80.html",                # index: D.3 what it cannot say, code, recap, end
    "part81.html",                # front matter: divider, F.1 contents, demo 73
    "part82.html",                # front matter: F.2 sidebars, F.3 preface, demo 74
    "part83.html",                # front matter: F.4 people, code, recap
    "part84.html",                # figures: divider, H.1 census, demo 75 atlas
    "part85.html",                # figures: H.2 shape and weight, demo 76
    "part86.html",                # figures: H.3 what a figure cannot say, code, recap
    "part87.html",                # sidebars: divider, I.1 the nineteen, demo 77
    "part88.html",                # sidebars: I.2 what asides are for, demo 78
    "part89.html",                # sidebars: I.3 the index check, code, recap
    "part90.html",                # concordance: divider, J.1 the join, demo 79
    "part91.html",                # concordance: J.2 distribution, demo 80
    "part92.html",                # concordance: J.3 limits, code, recap
    "part93.html",                # pointers: divider, K.1 the census, demo 81
    "part94.html",                # pointers: K.2 direction, demo 82
    "part95.html",                # pointers: K.3 unnamed figures, code, recap, index end
    "part96.html",                # voice: divider, L.1 the corpus, demo 83
    "part97.html",                # voice: L.2 pronouns and modals, demo 84
    "part98.html",                # voice: L.3 punctuation, code, recap
    "part99.html",                # listings: divider, M.1 the census, demo 85
    "part100.html",               # listings: M.2 one program three ways, demo 86
    "part101.html",               # listings: M.3 the holes, code, recap
    "part102.html",               # apparatus: divider, N.1 ten instruments, demo 87
    "part103.html",               # apparatus: N.2 where the machinery sits
    "part104.html",               # apparatus: N.3 twelve checks, demo 88, code, recap
    "part105.html",               # the page: divider, O.1 the page itself, demo 89
    "part106.html",               # the page: O.2 two faces and eight sizes, demo 90
    "part107.html",               # the page: O.3 the exceptions, code, recap
    "part108.html",               # the frame: divider, P.1 twelve openings, demo 91
    "part109.html",               # the frame: P.2 seven summaries, demo 92
    "part110.html",               # the frame: P.3 last words, code, recap
    "part111.html",               # the examples: divider, Q.1 five systems, demo 93
    "part112.html",               # the examples: Q.2 the garden
    "part113.html",               # the examples: Q.3 the zeroes, demo 94, code, recap
    "part114.html",               # the outline: divider, R.1 sixty-five sections, demo 95
    "part115.html",               # the outline: R.2 the template, demo 96
    "part116.html",               # the outline: R.3 the placeholder, code, recap
    "part117.html",               # the prose: divider, S.1 sentences, demo 97
    "part118.html",               # the prose: S.2 paragraphs
    "part119.html",               # the grain: S.3 the long tail, code, recap
    "part120.html",               # the cross-references: divider, T.1 addresses
    "part121.html",               # the cross-references: T.2 distance, demo 99
    "part122.html",               # the cross-references: T.3 the diagonal, demo 100, code
    "part123.html",               # the people: divider, U.1 the bench
    "part124.html",               # the people: U.2 the regulars, demo 101
    "part125.html",               # the people: U.3 the silence, code, recap, end
    "part8.html",                 # footer, lightbox
    "part5.html",                 # all scripts
]
FIGURES = {
    "{{FIG_1_1}}": "assets/ch1/fig1-1-key-hierarchies.png",
    "{{FIG_1_2}}": "assets/ch1/fig1-2-canonical-form.png",
    "{{FIG_1_3}}": "assets/ch1/fig1-3-algorithmic-decomposition.png",
    "{{FIG_1_4}}": "assets/ch1/fig1-4-object-oriented-decomposition.png",
    "{{FIG_2_1}}": "assets/ch2/fig2-1-topology-gen1-2.png",
    "{{FIG_2_2}}": "assets/ch2/fig2-2-topology-gen2-3.png",
    "{{FIG_2_3}}": "assets/ch2/fig2-3-topology-gen3.png",
    "{{FIG_2_4}}": "assets/ch2/fig2-4-topology-oo-small.png",
    "{{FIG_2_5}}": "assets/ch2/fig2-5-topology-oo-large.png",
    "{{FIG_2_6}}": "assets/ch2/fig2-6-temperature-sensor.png",
    "{{FIG_2_7}}": "assets/ch2/fig2-7-active-temperature-sensor.png",
    "{{FIG_2_8}}": "assets/ch2/fig2-8-growing-plan.png",
    "{{FIG_2_9}}": "assets/ch2/fig2-9-heater.png",
    "{{FIG_2_10}}": "assets/ch2/fig2-10-rose.png",
    "{{FIG_2_11}}": "assets/ch2/fig2-11-carrot.png",
    "{{FIG_2_12}}": "assets/ch2/fig2-12-cherrytree.png",
    "{{FIG_2_13}}": "assets/ch2/fig2-13-repeated-inheritance.png",
    "{{FIG_3_1}}": "assets/ch3/fig3-1-employee-class.png",
    "{{FIG_3_2}}": "assets/ch3/fig3-2-employee-objects.png",
    "{{FIG_3_3}}": "assets/ch3/fig3-3-employee-class-protected.png",
    "{{FIG_3_4}}": "assets/ch3/fig3-4-object-identity.png",
    "{{FIG_3_5}}": "assets/ch3/fig3-5-links.png",
    "{{FIG_3_6}}": "assets/ch3/fig3-6-aggregation-objects.png",
    "{{FIG_3_7}}": "assets/ch3/fig3-7-association.png",
    "{{FIG_3_8}}": "assets/ch3/fig3-8-inheritance-telemetry.png",
    "{{FIG_3_9}}": "assets/ch3/fig3-9-single-inheritance.png",
    "{{FIG_3_10}}": "assets/ch3/fig3-10-displayitem.png",
    "{{FIG_3_11}}": "assets/ch3/fig3-11-multiple-inheritance.png",
    "{{FIG_3_12}}": "assets/ch3/fig3-12-aggregation-classes.png",
    "{{FIG_4_1}}": "assets/ch4/fig4-1-problem-of-classification.png",
    "{{FIG_5_1}}": "assets/ch5/fig5-01.png",
    "{{FIG_5_2}}": "assets/ch5/fig5-02.png",
    "{{FIG_5_3}}": "assets/ch5/fig5-03.png",
    "{{FIG_5_4}}": "assets/ch5/fig5-04.png",
    "{{FIG_5_5}}": "assets/ch5/fig5-05.png",
    "{{FIG_5_6}}": "assets/ch5/fig5-06.png",
    "{{FIG_5_7}}": "assets/ch5/fig5-07.png",
    "{{FIG_5_8}}": "assets/ch5/fig5-08.png",
    "{{FIG_5_9}}": "assets/ch5/fig5-09.png",
    "{{FIG_5_10}}": "assets/ch5/fig5-10.png",
    "{{FIG_5_11}}": "assets/ch5/fig5-11.png",
    "{{FIG_5_12}}": "assets/ch5/fig5-12.png",
    "{{FIG_5_13}}": "assets/ch5/fig5-13.png",
    "{{FIG_5_14}}": "assets/ch5/fig5-14.png",
    "{{FIG_5_15}}": "assets/ch5/fig5-15.png",
    "{{FIG_5_16}}": "assets/ch5/fig5-16.png",
    "{{FIG_5_17}}": "assets/ch5/fig5-17.png",
    "{{FIG_5_18}}": "assets/ch5/fig5-18.png",
    "{{FIG_5_19}}": "assets/ch5/fig5-19.png",
    "{{FIG_5_20}}": "assets/ch5/fig5-20.png",
    "{{FIG_5_21}}": "assets/ch5/fig5-21.png",
    "{{FIG_5_22}}": "assets/ch5/fig5-22.png",
    "{{FIG_5_23}}": "assets/ch5/fig5-23.png",
    "{{FIG_5_24}}": "assets/ch5/fig5-24.png",
    "{{FIG_5_25}}": "assets/ch5/fig5-25.png",
    "{{FIG_5_26}}": "assets/ch5/fig5-26.png",
    "{{FIG_5_27}}": "assets/ch5/fig5-27.png",
    "{{FIG_5_28}}": "assets/ch5/fig5-28.png",
    "{{FIG_5_29}}": "assets/ch5/fig5-29.png",
    "{{FIG_5_30}}": "assets/ch5/fig5-30.png",
    "{{FIG_5_31}}": "assets/ch5/fig5-31.png",
    "{{FIG_5_32}}": "assets/ch5/fig5-32.png",
    "{{FIG_5_33}}": "assets/ch5/fig5-33.png",
    "{{FIG_5_34}}": "assets/ch5/fig5-34.png",
    "{{FIG_5_35}}": "assets/ch5/fig5-35.png",
    "{{FIG_5_36}}": "assets/ch5/fig5-36.png",
    "{{FIG_5_37}}": "assets/ch5/fig5-37.png",
    "{{FIG_5_38}}": "assets/ch5/fig5-38.png",
    "{{FIG_5_39}}": "assets/ch5/fig5-39.png",
    "{{FIG_5_40}}": "assets/ch5/fig5-40.png",
    "{{FIG_5_41}}": "assets/ch5/fig5-41.png",
    "{{FIG_5_42}}": "assets/ch5/fig5-42.png",
    "{{FIG_5_43}}": "assets/ch5/fig5-43.png",
    "{{FIG_5_44}}": "assets/ch5/fig5-44.png",
    "{{FIG_5_45}}": "assets/ch5/fig5-45.png",
    "{{FIG_5_46}}": "assets/ch5/fig5-46.png",
    "{{FIG_5_47}}": "assets/ch5/fig5-47.png",
    "{{FIG_5_48}}": "assets/ch5/fig5-48.png",
    "{{FIG_5_49}}": "assets/ch5/fig5-49.png",
    "{{FIG_5_50}}": "assets/ch5/fig5-50.png",
    "{{FIG_5_51}}": "assets/ch5/fig5-51.png",
    "{{FIG_5_52}}": "assets/ch5/fig5-52.png",
    "{{FIG_5_53}}": "assets/ch5/fig5-53.png",
    "{{FIG_5_54}}": "assets/ch5/fig5-54.png",
    "{{FIG_5_55}}": "assets/ch5/fig5-55.png",
    "{{FIG_5_56}}": "assets/ch5/fig5-56.png",
    "{{FIG_5_57}}": "assets/ch5/fig5-57.png",
    "{{FIG_5_58}}": "assets/ch5/fig5-58.png",
    "{{FIG_5_59}}": "assets/ch5/fig5-59.png",
    "{{FIG_5_60}}": "assets/ch5/fig5-60.png",
    "{{FIG_5_61}}": "assets/ch5/fig5-61.png",
    "{{FIG_5_62}}": "assets/ch5/fig5-62.png",
    "{{FIG_5_63}}": "assets/ch5/fig5-63.png",
    "{{FIG_5_64}}": "assets/ch5/fig5-64.png",
    "{{FIG_5_65}}": "assets/ch5/fig5-65.png",
    "{{FIG_5_66}}": "assets/ch5/fig5-66.png",
    "{{FIG_5_67}}": "assets/ch5/fig5-67.png",
    "{{FIG_5_68}}": "assets/ch5/fig5-68.png",
    "{{FIG_5_69}}": "assets/ch5/fig5-69.png",
    "{{FIG_5_70}}": "assets/ch5/fig5-70.png",
    "{{FIG_5_71}}": "assets/ch5/fig5-71.png",
    "{{FIG_5_72}}": "assets/ch5/fig5-72.png",
    "{{FIG_5_73}}": "assets/ch5/fig5-73.png",
    "{{FIG_5_74}}": "assets/ch5/fig5-74.png",
    "{{FIG_5_75}}": "assets/ch5/fig5-75.png",
    "{{FIG_5_76}}": "assets/ch5/fig5-76.png",
    "{{FIG_5_77}}": "assets/ch5/fig5-77.png",
    "{{FIG_5_78}}": "assets/ch5/fig5-78.png",
    "{{FIG_5_79}}": "assets/ch5/fig5-79.png",
    "{{FIG_5_80}}": "assets/ch5/fig5-80.png",
    "{{FIG_6_1}}": "assets/ch6/fig6-1.png",
    "{{FIG_6_2}}": "assets/ch6/fig6-2.png",
    "{{FIG_6_3}}": "assets/ch6/fig6-3.png",
    "{{FIG_6_4}}": "assets/ch6/fig6-4.png",
    "{{FIG_6_5}}": "assets/ch6/fig6-5.png",
    "{{FIG_6_6}}": "assets/ch6/fig6-6.png",
    "{{FIG_6_7}}": "assets/ch6/fig6-7.png",
    "{{FIG_8_1}}": "assets/ch8/fig8-01-sns-context.png",
    "{{FIG_8_2}}": "assets/ch8/fig8-02-mission-use-case-packages.png",
    "{{FIG_8_3}}": "assets/ch8/fig8-03-sns-logical-architecture.png",
    "{{FIG_8_4}}": "assets/ch8/fig8-04-operatens-refined.png",
    "{{FIG_8_5}}": "assets/ch8/fig8-05-initialize-black-box.png",
    "{{FIG_8_6}}": "assets/ch8/fig8-06-initialize-system-use-cases.png",
    "{{FIG_8_7}}": "assets/ch8/fig8-07-initialize-white-box.png",
    "{{FIG_8_8}}": "assets/ch8/fig8-08-component-diagram.png",
    "{{FIG_8_9}}": "assets/ch8/fig8-09-deployment-segments.png",
    "{{FIG_8_10}}": "assets/ch8/fig8-10-control-launch-white-box.png",
    "{{FIG_8_11}}": "assets/ch8/fig8-11-ground-segment-architecture.png",
    "{{FIG_8_12}}": "assets/ch8/fig8-12-launch-segment-architecture.png",
    "{{FIG_8_13}}": "assets/ch8/fig8-13-satellite-segment-architecture.png",
    "{{FIG_8_14}}": "assets/ch8/fig8-14-user-segment-architecture.png",
    "{{FIG_9_1}}": "assets/ch9/fig9-01-use-case-diagram.png",
    "{{FIG_9_2}}": "assets/ch9/fig9-02-route-train-scenario.png",
    "{{FIG_9_3}}": "assets/ch9/fig9-03-monitor-train-alternate.png",
    "{{FIG_9_4}}": "assets/ch9/fig9-04-interaction-overview.png",
    "{{FIG_9_5}}": "assets/ch9/fig9-05-ttms-in-the-field.png",
    "{{FIG_9_6}}": "assets/ch9/fig9-06-process-daily-train-orders.png",
    "{{FIG_9_7}}": "assets/ch9/fig9-07-deployment-diagram.png",
    "{{FIG_9_8}}": "assets/ch9/fig9-08-message-class-diagram.png",
    "{{FIG_9_9}}": "assets/ch9/fig9-09-message-passing.png",
    "{{FIG_9_10}}": "assets/ch9/fig9-10-trainplan-class-diagram.png",
    "{{FIG_9_11}}": "assets/ch9/fig9-11-train-schedule-planning.png",
    "{{FIG_9_12}}": "assets/ch9/fig9-12-display-utilities.png",
    "{{FIG_9_13}}": "assets/ch9/fig9-13-component-diagram.png",
    "{{FIG_10_1}}": "assets/ch10/fig10-01-blackboard-framework.png",
    "{{FIG_10_2}}": "assets/ch10/fig10-02-blackboard-class-diagram.png",
    "{{FIG_10_3}}": "assets/ch10/fig10-03-dependency-affirmation.png",
    "{{FIG_10_4}}": "assets/ch10/fig10-04-sentence-class.png",
    "{{FIG_10_5}}": "assets/ch10/fig10-05-cipherletter-word.png",
    "{{FIG_10_6}}": "assets/ch10/fig10-06-alphabet-class.png",
    "{{FIG_10_7}}": "assets/ch10/fig10-07-refined-blackboard.png",
    "{{FIG_10_8}}": "assets/ch10/fig10-08-knowledgesource-hierarchy.png",
    "{{FIG_10_9}}": "assets/ch10/fig10-09-evaluating-rules-scenario.png",
    "{{FIG_10_10}}": "assets/ch10/fig10-10-knowledgesource-preliminary.png",
    "{{FIG_10_11}}": "assets/ch10/fig10-11-knowledgesource-refined.png",
    "{{FIG_10_12}}": "assets/ch10/fig10-12-controller-state-machine.png",
    "{{FIG_10_13}}": "assets/ch10/fig10-13-composite-structure.png",
    "{{FIG_10_14}}": "assets/ch10/fig10-14-decipher-sequence.png",
    "{{FIG_10_15}}": "assets/ch10/fig10-15-assumption-mechanism.png",
    "{{FIG_10_16}}": "assets/ch10/fig10-16-action-class.png",
    "{{FIG_11_1}}": "assets/ch11/fig11-01-deployment-diagram.png",
    "{{FIG_12_1}}": "assets/ch12/fig12-01-top-level-use-case-model.png",
    "{{FIG_12_2}}": "assets/ch12/fig12-02-deployment-view-web-centric.png",
    "{{FIG_12_3}}": "assets/ch12/fig12-03-server-farm-deployment.png",
    "{{FIG_12_4}}": "assets/ch12/fig12-04-logical-view-components.png",
    "{{FIG_12_5}}": "assets/ch12/fig12-05-logical-view-objects.png",
    "{{FIG_12_6}}": "assets/ch12/fig12-06-http-get-sequence.png",
    "{{FIG_12_7}}": "assets/ch12/fig12-07-implementation-model.png",
    "{{FIG_12_8}}": "assets/ch12/fig12-08-ux-model-high-level.png",
    "{{FIG_12_9}}": "assets/ch12/fig12-09-vtshome-detail.png",
    "{{FIG_12_10}}": "assets/ch12/fig12-10-analysis-model.png",
    "{{FIG_12_11}}": "assets/ch12/fig12-11-request-state-machine.png",
    "{{FIG_12_12}}": "assets/ch12/fig12-12-restriction-hierarchy.png",
    "{{FIG_12_13}}": "assets/ch12/fig12-13-coworker-restriction.png",
    "{{FIG_12_14}}": "assets/ch12/fig12-14-validation-result.png",
    "{{FIG_12_15}}": "assets/ch12/fig12-15-restriction-relationships.png",
    "{{FIG_12_16}}": "assets/ch12/fig12-16-restriction-parameters.png",
    "{{FIG_12_17}}": "assets/ch12/fig12-17-validation-object-diagram.png",
    "{{FIG_12_18}}": "assets/ch12/fig12-18-validation-communication.png",
    "{{FIG_12_19}}": "assets/ch12/fig12-19-category-entity-design.png",
    "{{FIG_12_20}}": "assets/ch12/fig12-20-category-design-elements.png",
    "{{FIG_12_21}}": "assets/ch12/fig12-21-category-facade.png",
    "{{FIG_12_22}}": "assets/ch12/fig12-22-sdo-objects.png",
    "{{FIG_12_23}}": "assets/ch12/fig12-23-primary-key-beans.png",
    "{{FIG_12_24}}": "assets/ch12/fig12-24-category-facade-sequence.png",
    "{{FIG_12_25}}": "assets/ch12/fig12-25-site-layout.png",
    "{{FIG_12_26}}": "assets/ch12/fig12-26-presentation-business-tiers.png",
    "{{FIG_A_1}}": "assets/appA/figA-1-genealogy-of-languages.png",
    "{{FIG_A_2}}": "assets/appA/figA-2-generic-uml-classes.png",
    "{{FIG_11_2}}": "assets/ch11/fig11-02-timedate-lifecycle.png",
    "{{FIG_11_3}}": "assets/ch11/fig11-03-temperature-sensor-calibration.png",
    "{{FIG_11_4}}": "assets/ch11/fig11-04-sensor-hierarchy.png",
    "{{FIG_11_5}}": "assets/ch11/fig11-05-display-panel.png",
    "{{FIG_11_6}}": "assets/ch11/fig11-06-timer-interaction.png",
    "{{FIG_11_7}}": "assets/ch11/fig11-07-primary-use-cases.png",
    "{{FIG_11_8}}": "assets/ch11/fig11-08-monitoring-scenario.png",
    "{{FIG_11_9}}": "assets/ch11/fig11-09-sampler-display-manager.png",
    "{{FIG_11_10}}": "assets/ch11/fig11-10-derived-measurements.png",
    "{{FIG_11_11}}": "assets/ch11/fig11-11-user-keypad.png",
    "{{FIG_11_12}}": "assets/ch11/fig11-12-input-manager-state-machine.png",
    "{{FIG_11_13}}": "assets/ch11/fig11-13-time-frame-processing.png",
    "{{FIG_11_14}}": "assets/ch11/fig11-14-architecture.png",
    "{{FIG_11_15}}": "assets/ch11/fig11-15-timer-design.png",
    "{{FIG_11_16}}": "assets/ch11/fig11-16-sampler-interface.png",
    "{{FIG_11_17}}": "assets/ch11/fig11-17-sensors-interface.png",
    "{{FIG_11_18}}": "assets/ch11/fig11-18-sampler-design.png",
    "{{FIG_11_19}}": "assets/ch11/fig11-19-frame-mechanism.png",
    "{{FIG_11_20}}": "assets/ch11/fig11-20-sensor-design.png",
    "{{FIG_11_21}}": "assets/ch11/fig11-21-calibrating-sensor-design.png",
    "{{FIG_11_22}}": "assets/ch11/fig11-22-historical-sensor-design.png",
    "{{FIG_11_23}}": "assets/ch11/fig11-23-trend-sensor-design.png",
    "{{FIG_11_24}}": "assets/ch11/fig11-24-temperature-sensor-design.png",
    "{{FIG_11_25}}": "assets/ch11/fig11-25-display-manager-interface.png",
    "{{FIG_11_26}}": "assets/ch11/fig11-26-key-enumeration.png",
    "{{FIG_11_27}}": "assets/ch11/fig11-27-keypad-design.png",
    "{{FIG_11_28}}": "assets/ch11/fig11-28-input-manager-interface.png",
    "{{FIG_11_29}}": "assets/ch11/fig11-29-sampler-revised-interface.png",
    "{{FIG_11_30}}": "assets/ch11/fig11-30-input-state-enumeration.png",
    "{{FIG_11_31}}": "assets/ch11/fig11-31-input-manager-with-input-state.png",
}

CPP_KEYWORDS = {
    "alignas", "auto", "bool", "break", "case", "catch", "char", "class", "const",
    "constexpr", "continue", "default", "delete", "do", "double", "else", "enum",
    "explicit", "extern", "false", "float", "for", "friend", "if", "inline", "int",
    "long", "namespace", "new", "noexcept", "nullptr", "operator", "private",
    "protected", "public", "return", "short", "signed", "sizeof", "static", "static_cast",
    "struct", "switch", "template", "this", "throw", "true", "try", "typedef",
    "typename", "union", "unsigned", "using", "virtual", "void", "while", "override",
    "std",
}

TOKEN_RE = re.compile(
    r"(?P<comment>//[^\n]*|/\*.*?\*/)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<pre>^[ \t]*\#[^\n]*)"
    r"|(?P<number>\b(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?)\b)"
    r"|(?P<word>[A-Za-z_]\w*)"
    r"|(?P<other>[\s\S])",
    re.MULTILINE | re.DOTALL,
)


def highlight_cpp(code: str) -> str:
    """A small, careful C++ highlighter: everything not a token is escaped."""
    out = []
    for m in TOKEN_RE.finditer(code):
        kind = m.lastgroup
        text = m.group(0)
        escaped = html.escape(text, quote=False)
        if kind == "comment":
            out.append(f'<span class="tok-com">{escaped}</span>')
        elif kind == "string":
            out.append(f'<span class="tok-str">{escaped}</span>')
        elif kind == "pre":
            out.append(f'<span class="tok-key">{escaped}</span>')
        elif kind == "number":
            out.append(f'<span class="tok-num">{escaped}</span>')
        elif kind == "word":
            if text in CPP_KEYWORDS:
                out.append(f'<span class="tok-key">{escaped}</span>')
            else:
                tail = code[m.end():m.end() + 2].lstrip()
                if tail.startswith("(") and not text[0].isupper():
                    out.append(f'<span class="tok-fn">{escaped}</span>')
                elif text[0].isupper():
                    out.append(f'<span class="tok-fn">{escaped}</span>')
                else:
                    out.append(escaped)
        else:
            out.append(escaped)
    return "".join(out)


def data_uri(path: pathlib.Path) -> str:
    raw = path.read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def main() -> int:
    chunks = []
    for name in PARTS:
        p = SRC / name
        if not p.exists():
            print(f"missing {p}", file=sys.stderr)
            return 1
        chunks.append(p.read_text(encoding="utf-8"))
    doc = "\n".join(chunks)

    for placeholder, rel in FIGURES.items():
        path = ROOT / rel
        if not path.exists():
            print(f"missing figure {path}", file=sys.stderr)
            return 1
        doc = doc.replace(placeholder, data_uri(path))

    code = (ROOT / "demo/master_file_update.cpp").read_text(encoding="utf-8")
    run_out = (ROOT / "demo/run-output.txt").read_text(encoding="utf-8")
    obj_code = (ROOT / "demo/object_model.cpp").read_text(encoding="utf-8")
    obj_out = (ROOT / "demo/object-model-output.txt").read_text(encoding="utf-8")
    ch3_code = (ROOT / "demo/classes_and_objects.cpp").read_text(encoding="utf-8")
    ch3_out = (ROOT / "demo/classes-objects-output.txt").read_text(encoding="utf-8")
    ch4_code = (ROOT / "demo/classification.cpp").read_text(encoding="utf-8")
    ch4_out = (ROOT / "demo/classification-output.txt").read_text(encoding="utf-8")
    ch5_code = (ROOT / "demo/notation.cpp").read_text(encoding="utf-8")
    ch5_out = (ROOT / "demo/notation-output.txt").read_text(encoding="utf-8")
    ch6_code = (ROOT / "demo/process.cpp").read_text(encoding="utf-8")
    ch6_out = (ROOT / "demo/process-output.txt").read_text(encoding="utf-8")
    ch7_code = (ROOT / "demo/pragmatics.cpp").read_text(encoding="utf-8")
    ch7_out = (ROOT / "demo/pragmatics-output.txt").read_text(encoding="utf-8")
    ch8_code = (ROOT / "demo/architecture.cpp").read_text(encoding="utf-8")
    ch8_out = (ROOT / "demo/architecture-output.txt").read_text(encoding="utf-8")
    ch9_code = (ROOT / "demo/control_system.cpp").read_text(encoding="utf-8")
    ch9_out = (ROOT / "demo/control_system-output.txt").read_text(encoding="utf-8")
    ch10_code = (ROOT / "demo/cryptanalysis.cpp").read_text(encoding="utf-8")
    ch10_out = (ROOT / "demo/cryptanalysis-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_CPP}}", highlight_cpp(code))
    doc = doc.replace("{{CODE_OUT}}", html.escape(run_out, quote=False))
    doc = doc.replace("{{CODE_OBJ}}", highlight_cpp(obj_code))
    doc = doc.replace("{{CODE_OBJ_OUT}}", html.escape(obj_out, quote=False))
    doc = doc.replace("{{CODE_OBJ3}}", highlight_cpp(ch3_code))
    doc = doc.replace("{{CODE_OBJ3_OUT}}", html.escape(ch3_out, quote=False))
    doc = doc.replace("{{CODE_OBJ4}}", highlight_cpp(ch4_code))
    doc = doc.replace("{{CODE_OBJ4_OUT}}", html.escape(ch4_out, quote=False))
    doc = doc.replace("{{CODE_OBJ5}}", highlight_cpp(ch5_code))
    doc = doc.replace("{{CODE_OBJ5_OUT}}", html.escape(ch5_out, quote=False))
    doc = doc.replace("{{CODE_OBJ6}}", highlight_cpp(ch6_code))
    doc = doc.replace("{{CODE_OBJ6_OUT}}", html.escape(ch6_out, quote=False))
    doc = doc.replace("{{CODE_OBJ7}}", highlight_cpp(ch7_code))
    doc = doc.replace("{{CODE_OBJ7_OUT}}", html.escape(ch7_out, quote=False))
    doc = doc.replace("{{CODE_OBJ8}}", highlight_cpp(ch8_code))
    doc = doc.replace("{{CODE_OBJ8_OUT}}", html.escape(ch8_out, quote=False))
    doc = doc.replace("{{CODE_OBJ9}}", highlight_cpp(ch9_code))
    doc = doc.replace("{{CODE_OBJ9_OUT}}", html.escape(ch9_out, quote=False))
    doc = doc.replace("{{CODE_OBJ10}}", highlight_cpp(ch10_code))
    doc = doc.replace("{{CODE_OBJ10_OUT}}", html.escape(ch10_out, quote=False))
    ch11_code = (ROOT / "demo/weather_station.cpp").read_text(encoding="utf-8")
    ch11_out = (ROOT / "demo/weather_station-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_OBJ11}}", highlight_cpp(ch11_code))
    doc = doc.replace("{{CODE_OBJ11_OUT}}", html.escape(ch11_out, quote=False))
    ch12_code = (ROOT / "demo/vacation_tracking.cpp").read_text(encoding="utf-8")
    ch12_out = (ROOT / "demo/vacation_tracking-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_OBJ12}}", highlight_cpp(ch12_code))
    doc = doc.replace("{{CODE_OBJ12_OUT}}", html.escape(ch12_out, quote=False))
    appa_code = (ROOT / "demo/programming_languages.cpp").read_text(encoding="utf-8")
    appa_out = (ROOT / "demo/programming_languages-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_OBJ13}}", highlight_cpp(appa_code))
    doc = doc.replace("{{CODE_OBJ13_OUT}}", html.escape(appa_out, quote=False))
    appb_code = (ROOT / "demo/reading_map.cpp").read_text(encoding="utf-8")
    appb_out = (ROOT / "demo/reading_map-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_RD}}", highlight_cpp(appb_code))
    doc = doc.replace("{{CODE_RD_OUT}}", html.escape(appb_out, quote=False))
    nt_code = (ROOT / "demo/notes_index.cpp").read_text(encoding="utf-8")
    nt_out = (ROOT / "demo/notes_index-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_NT}}", highlight_cpp(nt_code))
    doc = doc.replace("{{CODE_NT_OUT}}", html.escape(nt_out, quote=False))
    gl_code = (ROOT / "demo/glossary_index.cpp").read_text(encoding="utf-8")
    gl_out = (ROOT / "demo/glossary_index-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_GL}}", highlight_cpp(gl_code))
    doc = doc.replace("{{CODE_GL_OUT}}", html.escape(gl_out, quote=False))
    bb_code = (ROOT / "demo/bibliography_index.cpp").read_text(encoding="utf-8")
    bb_out = (ROOT / "demo/bibliography_index-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_BB}}", highlight_cpp(bb_code))
    doc = doc.replace("{{CODE_BB_OUT}}", html.escape(bb_out, quote=False))
    ix_code = (ROOT / "demo/index_census.cpp").read_text(encoding="utf-8")
    ix_out = (ROOT / "demo/index_census-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_IX}}", highlight_cpp(ix_code))
    doc = doc.replace("{{CODE_IX_OUT}}", html.escape(ix_out, quote=False))
    fm_code = (ROOT / "demo/front_matter_census.cpp").read_text(encoding="utf-8")
    fm_out = (ROOT / "demo/front_matter_census-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_FM}}", highlight_cpp(fm_code))
    doc = doc.replace("{{CODE_FM_OUT}}", html.escape(fm_out, quote=False))
    fg_code = (ROOT / "demo/figure_atlas.cpp").read_text(encoding="utf-8")
    fg_out = (ROOT / "demo/figure_atlas-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_FG}}", highlight_cpp(fg_code))
    doc = doc.replace("{{CODE_FG_OUT}}", html.escape(fg_out, quote=False))
    sb_code = (ROOT / "demo/sidebar_census.cpp").read_text(encoding="utf-8")
    sb_out = (ROOT / "demo/sidebar_census-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_SB}}", highlight_cpp(sb_code))
    doc = doc.replace("{{CODE_SB_OUT}}", html.escape(sb_out, quote=False))
    ls_code = (ROOT / "demo/listings.cpp").read_text(encoding="utf-8")
    ls_out = (ROOT / "demo/listings-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_LS}}", highlight_cpp(ls_code))
    doc = doc.replace("{{CODE_LS_OUT}}", html.escape(ls_out, quote=False))

    ap_code = (ROOT / "demo/apparatus.cpp").read_text(encoding="utf-8")
    ap_out = (ROOT / "demo/apparatus-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_AP}}", highlight_cpp(ap_code))
    doc = doc.replace("{{CODE_AP_OUT}}", html.escape(ap_out, quote=False))

    pg_code = (ROOT / "demo/page_metrics.cpp").read_text(encoding="utf-8")
    pg_out = (ROOT / "demo/page_metrics-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_PG}}", highlight_cpp(pg_code))
    doc = doc.replace("{{CODE_PG_OUT}}", html.escape(pg_out, quote=False))

    fr_code = (ROOT / "demo/frame.cpp").read_text(encoding="utf-8")
    fr_out = (ROOT / "demo/frame-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_FR}}", highlight_cpp(fr_code))
    doc = doc.replace("{{CODE_FR_OUT}}", html.escape(fr_out, quote=False))

    ex_code = (ROOT / "demo/examples.cpp").read_text(encoding="utf-8")
    ex_out = (ROOT / "demo/examples-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_EX}}", highlight_cpp(ex_code))
    doc = doc.replace("{{CODE_EX_OUT}}", html.escape(ex_out, quote=False))

    ou_code = (ROOT / "demo/outline.cpp").read_text(encoding="utf-8")
    ou_out = (ROOT / "demo/outline-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_OU}}", highlight_cpp(ou_code))
    doc = doc.replace("{{CODE_OU_OUT}}", html.escape(ou_out, quote=False))

    pr_code = (ROOT / "demo/prose.cpp").read_text(encoding="utf-8")
    pr_out = (ROOT / "demo/prose-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_PR}}", highlight_cpp(pr_code))
    doc = doc.replace("{{CODE_PR_OUT}}", html.escape(pr_out, quote=False))

    vb_code = (ROOT / "demo/vocabulary.cpp").read_text(encoding="utf-8")
    vb_out = (ROOT / "demo/vocabulary-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_VB}}", highlight_cpp(vb_code))
    doc = doc.replace("{{CODE_VB_OUT}}", html.escape(vb_out, quote=False))

    xr_code = (ROOT / "demo/xrefs.cpp").read_text(encoding="utf-8")
    xr_out = (ROOT / "demo/xrefs-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_XR}}", highlight_cpp(xr_code))
    doc = doc.replace("{{CODE_XR_OUT}}", html.escape(xr_out, quote=False))

    pp_code = (ROOT / "demo/people.cpp").read_text(encoding="utf-8")
    pp_out = (ROOT / "demo/people-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_PP}}", highlight_cpp(pp_code))
    doc = doc.replace("{{CODE_PP_OUT}}", html.escape(pp_out, quote=False))
    pr_code = (ROOT / "demo/prose.cpp").read_text(encoding="utf-8")
    pr_out = (ROOT / "demo/prose-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_PR}}", highlight_cpp(pr_code))
    doc = doc.replace("{{CODE_PR_OUT}}", html.escape(pr_out, quote=False))

    vb_code = (ROOT / "demo/vocabulary.cpp").read_text(encoding="utf-8")
    vb_out = (ROOT / "demo/vocabulary-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_VB}}", highlight_cpp(vb_code))
    doc = doc.replace("{{CODE_VB_OUT}}", html.escape(vb_out, quote=False))

    xr_code = (ROOT / "demo/xrefs.cpp").read_text(encoding="utf-8")
    xr_out = (ROOT / "demo/xrefs-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_XR}}", highlight_cpp(xr_code))
    doc = doc.replace("{{CODE_XR_OUT}}", html.escape(xr_out, quote=False))

    pp_code = (ROOT / "demo/people.cpp").read_text(encoding="utf-8")
    pp_out = (ROOT / "demo/people-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_PP}}", highlight_cpp(pp_code))
    doc = doc.replace("{{CODE_PP_OUT}}", html.escape(pp_out, quote=False))
    cr_code = (ROOT / "demo/crefs.cpp").read_text(encoding="utf-8")
    cr_out = (ROOT / "demo/crefs-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_CR}}", highlight_cpp(cr_code))
    doc = doc.replace("{{CODE_CR_OUT}}", html.escape(cr_out, quote=False))
    cc_code = (ROOT / "demo/concordance.cpp").read_text(encoding="utf-8")
    cc_out = (ROOT / "demo/concordance-output.txt").read_text(encoding="utf-8")
    doc = doc.replace("{{CODE_CC}}", highlight_cpp(cc_code))
    doc = doc.replace("{{CODE_CC_OUT}}", html.escape(cc_out, quote=False))

    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", doc)
    if leftover:
        print(f"unreplaced placeholders: {sorted(set(leftover))}", file=sys.stderr)
        return 1

    OUT.write_text(doc, encoding="utf-8")
    kb = OUT.stat().st_size / 1024
    print(f"wrote {OUT.relative_to(ROOT)}  ({kb:,.0f} KB, {doc.count(chr(10)):,} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
