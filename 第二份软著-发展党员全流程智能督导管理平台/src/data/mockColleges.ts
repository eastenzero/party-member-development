export interface MockBranch {
    id: string;
    name: string;
}

export interface MockCollege {
    id: string;
    name: string;
    shortName: string;
    branches: MockBranch[];
}

export const mockColleges: MockCollege[] = [
    {
        id: "college-info",
        name: "信息工程学院",
        shortName: "信工",
        branches: [
            { id: "branch-info-undergrad-1", name: "本科生第一党支部" },
            { id: "branch-info-undergrad-2", name: "本科生第二党支部" },
            { id: "branch-info-grad", name: "研究生党支部" },
        ],
    },
    {
        id: "college-marxism",
        name: "马克思主义学院",
        shortName: "马院",
        branches: [
            { id: "branch-marxism-undergrad", name: "本科生党支部" },
            { id: "branch-marxism-grad", name: "研究生党支部" },
            { id: "branch-marxism-faculty", name: "师生联合党支部" },
        ],
    },
    {
        id: "college-economics",
        name: "经济管理学院",
        shortName: "经管",
        branches: [
            { id: "branch-economics-undergrad-1", name: "本科生第一党支部" },
            { id: "branch-economics-undergrad-2", name: "本科生第二党支部" },
            { id: "branch-economics-grad", name: "研究生党支部" },
        ],
    },
    {
        id: "college-mechanical",
        name: "机械与车辆工程学院",
        shortName: "机车",
        branches: [
            { id: "branch-mechanical-undergrad-1", name: "本科生第一党支部" },
            { id: "branch-mechanical-undergrad-2", name: "本科生第二党支部" },
            { id: "branch-mechanical-grad", name: "研究生党支部" },
        ],
    },
    {
        id: "college-materials",
        name: "材料科学与工程学院",
        shortName: "材料",
        branches: [
            { id: "branch-materials-undergrad", name: "本科生党支部" },
            { id: "branch-materials-grad-1", name: "研究生第一党支部" },
            { id: "branch-materials-grad-2", name: "研究生第二党支部" },
        ],
    },
    {
        id: "college-foreign",
        name: "外国语学院",
        shortName: "外语",
        branches: [
            { id: "branch-foreign-undergrad-1", name: "本科生第一党支部" },
            { id: "branch-foreign-undergrad-2", name: "本科生第二党支部" },
            { id: "branch-foreign-grad", name: "研究生党支部" },
        ],
    },
    {
        id: "college-art",
        name: "艺术设计学院",
        shortName: "艺设",
        branches: [
            { id: "branch-art-undergrad-1", name: "本科生第一党支部" },
            { id: "branch-art-undergrad-2", name: "本科生第二党支部" },
            { id: "branch-art-grad", name: "研究生党支部" },
        ],
    },
    {
        id: "college-law",
        name: "法学院",
        shortName: "法学",
        branches: [
            { id: "branch-law-undergrad", name: "本科生党支部" },
            { id: "branch-law-grad", name: "研究生党支部" },
            { id: "branch-law-joint", name: "师生联合党支部" },
        ],
    },
];
