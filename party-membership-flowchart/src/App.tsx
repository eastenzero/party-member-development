import React from 'react';

const flowData = {
  phase1: {
    title: "一、申请入党",
    boxes: [
      {
        id: "01", title: "递交入党申请书",
        items: [
          { k: "条件", v: "年满18岁的中国公民; 承认党的纲领和章程; 愿意参加党的一个组织并在其中积极工作; 愿意执行党的决议; 按期交纳党费。" },
          { k: "要求", v: "向工作、学习所在单位党组织提出入党申请; 没有工作、学习单位或工作、学习单位未建立党组织的, 向居住地党组织提出入党申请; 流动人员还可以向单位所在地党组织或单位主管部门党组织、流动党员党组织提出入党申请。" },
          { k: "注意", v: "本人提出; 书面申请。" }
        ]
      },
      {
        id: "02", title: "党组织派人谈话",
        items: [
          { k: "时间", v: "收到入党申请书后1个月内。" },
          { k: "主体", v: "党支部书记、副书记或组织委员。" },
          { k: "内容", v: "了解入党申请人基本情况; 介绍入党条件和程序; 加强教育引导。" }
        ]
      }
    ]
  },
  phase2: {
    title: "二、入党积极分子的确定和培养教育",
    boxes: [
      {
        id: "03", title: "推荐和确定入党积极分子",
        items: [
          { k: "范围", v: "已递交入党申请书且党组织已派人谈话的人员。" },
          { k: "方式", v: "党员推荐、群团组织推优等方式。" },
          { k: "决定", v: "支部委员会集体研究决定。" },
          { k: "注意", v: "综合运用推荐结果, 防止简单以票取人。" }
        ]
      },
      {
        id: "04", title: "上级党委备案",
        items: [
          { k: "材料", v: "入党申请人基本情况; 推荐和确定情况; 支部委员会意见等。" },
          { k: "要求", v: "了解入党积极分子是否具备条件; 手续是否齐全。" }
        ]
      },
      {
        id: "05", title: "指定培养联系人",
        items: [
          { k: "数量", v: "1-2名正式党员。" },
          { k: "任务", v: "向入党积极分子介绍党的基本知识; 了解入党积极分子的政治觉悟、道德品质、现实表现和家庭情况等, 做好培养教育工作, 引导入党积极分子端正入党动机; 及时向党支部汇报入党积极分子情况; 向党支部提出能否将入党积极分子列为发展对象的意见。" }
        ]
      },
      {
        id: "06", title: "培养教育考察",
        items: [
          { k: "方法", v: "吸收入党分子听党课、参加党内有关活动, 分配一定的社会工作, 集中培训等。" },
          { k: "目的", v: "使入党分子懂得党的性质、纲领、宗旨、组织原则、纪律、党员的义务和权力, 帮助端正入党动机, 确立为共产主义事业奋斗终身的信念。" },
          { k: "要求", v: "党支部每半年对入党积极分子进行一次考察。基层党委每年对入党积极分子队伍状况作一次分析。" },
          { k: "注意", v: "入党积极分子工作、学习单位(居住地)发生变动时, 应及时报告原单位(居住地)党组织。原单位(居住地)党组织应及时转交材料。接收单位党组织认真审查材料, 做好接续培养, 培养教育时间可连续计算。" }
        ]
      }
    ]
  },
  phase3: {
    title: "三、发展对象的确定和考察",
    boxes: [
      {
        id: "07", title: "确认发展对象",
        items: [
          { k: "条件", v: "经过一年以上培养教育和考察, 基本具备党员条件。" },
          { k: "要求", v: "听取党小组、培养联系人、党员和群众意见。" },
          { k: "确定", v: "支部委员会讨论同意, 确定发展对象人选。" }
        ]
      },
      {
        id: "08", title: "报上级党委备案",
        items: [
          { k: "要求", v: "认真审查、提出意见。" },
          { k: "注意", v: "同意后列为发展对象。" }
        ]
      },
      {
        id: "09", title: "确认入党介绍人",
        items: [
          { k: "数量", v: "2名正式党员。" },
          { k: "方式", v: "一般由培养联系人担任, 也可由党组织指定。" },
          { k: "要求", v: "入党介绍人认真完成培养、教育任务。" },
          { k: "注意", v: "受留党察看处分、尚未恢复党员权利的党员, 不能作入党介绍人。" }
        ]
      },
      {
        id: "10", title: "进行政治审查",
        items: [
          { k: "内容", v: "对党的理论和路线、方针、政策的态度; 政治历史和在重大政治斗争中的表现; 遵纪守法和遵守社会公德情况; 直系亲属和与本人关系密切的主要社会关系的政治情况。" },
          { k: "方法", v: "同本人谈话、查阅档案资料、找有关单位和人员了解情况以及必要的函调或外调。对流动人员中的发展对象还应当征求户籍所在地和居住地基层党组织的意见。" },
          { k: "要求", v: "政治审查必须严肃认真、实事求是, 注重本人的一贯表现。审查情况形成结论性材料。" },
          { k: "注意", v: "未经政治审查或政治审查不合格的, 不能发展入党。" }
        ]
      },
      {
        id: "11", title: "开展集中培训",
        items: [
          { k: "主体", v: "基层党委或县级党委组织部门。" },
          { k: "时间", v: "不少于3天或不少于24学时。" },
          { k: "注意", v: "未经培训的, 除个别特殊情况外, 不能发展入党。" }
        ]
      }
    ]
  },
  phase4: {
    title: "四、预备党员的接收",
    boxes: [
      {
        id: "12", title: "支部委员会审查",
        items: [
          { k: "要求", v: "征求党员和群众的意见, 对发展对象进行严格审查, 集体讨论是否合格。" }
        ]
      },
      {
        id: "13", title: "上级党委预审",
        items: [
          { k: "方式", v: "审查发展对象条件、培养教育情况等, 根据需要, 听取执纪执法等部门意见。" },
          { k: "要求", v: "审查结果书面通知党支部; 向审查合格的发展对象发放《中国共产党入党志愿书》。" },
          { k: "注意", v: "发展对象未来三个月内将离开工作、学习单位的, 一般不办理接收预备党员手续。" }
        ]
      },
      {
        id: "14", title: "填写入党志愿书",
        items: [
          { k: "要求", v: "在入党介绍人指导下, 由本人按照要求如实填写。" }
        ]
      },
      {
        id: "15", title: "支部大会讨论",
        items: [
          { k: "程序", v: "(1)发展对象汇报个人情况; (2)入党介绍人介绍发展对象有关情况、表明意见; (3)支部委员会报告审查情况; (4)与会党员充分讨论, 投票表决。" },
          { k: "注意", v: "有表决权的到会人数必须超过应到会有表决权人数的半数, 才能开会; 赞成人数超过应到会有表决权的正式党员的半数, 方可通过。讨论两个以上发展对象入党时, 必须逐个讨论和表决。" }
        ]
      },
      {
        id: "16", title: "上级党委派人谈话",
        items: [
          { k: "时间", v: "党委审批前。" },
          { k: "人员", v: "党委委员或组织员。" },
          { k: "目的", v: "作进一步了解, 并帮助发展对象提高对党的认识。" },
          { k: "要求", v: "谈话人应当将谈话情况和自己对发展对象能否入党的意见, 如实填写在《中国共产党入党志愿书》上, 并向党委汇报。" }
        ]
      },
      {
        id: "17", title: "上级党委审批",
        items: [
          { k: "内容", v: "是否具备党员条件 入党手续是否完备。" },
          { k: "要求", v: "集体讨论和表决, 两个以上发展对象应当逐个审议和表决。" },
          { k: "时间", v: "3个月内 特殊情况不超过6个月。" },
          { k: "注意", v: "党总支、乡镇(街道)所属的基层党委以及党组不能审批预备党员, 除另有规定外, 临时党组织不能接收、审批预备党员。" }
        ]
      },
      {
        id: "18", title: "再上一级党委组织部门备案",
        items: [
          { k: "目的", v: "掌握预备党员结构、分布、质量、等情况; 发现问题, 及时解决。" }
        ]
      }
    ]
  },
  phase5: {
    title: "五、预备党员的教育考察和转正",
    boxes: [
      {
        id: "19", title: "编入党支部和党小组",
        items: [
          { k: "要求", v: "及时编入; 继续进行教育和考察。" }
        ]
      },
      {
        id: "20", title: "入党宣誓",
        items: [
          { k: "组织", v: "基层党委或党支部(党总支)。" },
          { k: "程序", v: "(1)奏《国际歌》; (2)党组织负责同志致辞; (3)预备党员宣誓; (4)参加宣誓的预备党员代表发言; (5)党组织负责同志讲话, 提出要求。" },
          { k: "要求", v: "在正式场合举行; 严肃认真; 庄重简朴; 严密紧凑。" }
        ]
      },
      {
        id: "21", title: "继续教育考察",
        items: [
          { k: "方式", v: "参加党的组织生活、听本人汇报、个别谈心、集中培训、实践锻炼等。" },
          { k: "时间", v: "预备期为1年。" }
        ]
      },
      {
        id: "22", title: "提出转正申请",
        items: [
          { k: "要求", v: "预备期满, 书面提出申请。" }
        ]
      },
      {
        id: "23", title: "支部大会讨论",
        items: [
          { k: "准备", v: "党小组提出意见; 党支部征求党员和群众的意见; 支部委员会审查。" },
          { k: "程序", v: "参照接收预备党员的程序。" },
          { k: "结果", v: "认真履行党员义务、具备党员条件的, 按期转为正式党员; 需要继续考察和教育的, 可以延长1次预备期, 延长时间不能少于半年, 最长不超过1年; 不履行党员义务、不具备党员条件的, 取消预备党员资格。" }
        ]
      },
      {
        id: "24", title: "上级党委审批",
        items: [
          { k: "时间", v: "3个月内。" },
          { k: "要求", v: "审批结果及时通知党支部。党支部书记应当同本人谈话, 并将审批结果在党员大会上宣布。" },
          { k: "注意", v: "党员的党龄从预备期满转为正式党员之日算起。" }
        ]
      },
      {
        id: "25", title: "材料归档",
        items: [
          { k: "内容", v: "《中国共产党入党志愿书》、入党申请书、政治审查材料、转正申请书、培养教育考察材料。" },
          { k: "要求", v: "有人事档案的, 存入本人人事档案; 无人事档案的, 建立党员档案, 由所在党委或县级党委组织部门保存。" }
        ]
      }
    ]
  }
};

const FlowBox = ({ data, className = "" }: { data: any, className?: string }) => (
  <div className={`border-2 border-red-600 rounded-lg bg-white flex flex-col overflow-hidden shadow-sm hover:shadow-md transition-shadow ${className}`}>
    <div className="flex items-stretch border-b-2 border-red-600 min-h-[40px]">
      <div className="bg-red-600 text-white font-bold px-3 py-1 flex items-center justify-center text-xl w-12 shrink-0">
        {data.id}
      </div>
      <div className="text-red-700 font-bold px-3 py-1 flex items-center flex-1 bg-red-50 text-sm md:text-base leading-tight">
        {data.title}
      </div>
    </div>
    <div className="p-3 text-xs md:text-sm leading-relaxed space-y-2 flex-1 text-gray-800">
      {data.items.map((item: any, i: number) => (
        <div key={i} className="flex items-start">
          <span className="text-red-600 mr-1 mt-[2px] shrink-0">★</span>
          <span>
            <span className="text-red-600 font-bold">{item.k}:</span> {item.v}
          </span>
        </div>
      ))}
    </div>
  </div>
);

const BlockArrowRight = () => (
  <div className="flex items-center justify-center w-8 shrink-0">
    <svg viewBox="0 0 24 24" className="w-full h-8 fill-red-600 drop-shadow-sm">
      <path d="M4 10h10V4l8 8-8 8v-6H4z" />
    </svg>
  </div>
);

const BlockArrowLeft = () => (
  <div className="flex items-center justify-center w-8 shrink-0">
    <svg viewBox="0 0 24 24" className="w-full h-8 fill-red-600 drop-shadow-sm">
      <path d="M20 10H10V4l-8 8 8 8v-6h10z" />
    </svg>
  </div>
);

const BlockArrowDown = () => (
  <div className="flex items-center justify-center h-10 w-full">
    <svg viewBox="0 0 24 24" className="h-full w-8 fill-red-600 drop-shadow-sm">
      <path d="M10 4v10H4l8 8 8-8h-6V4z" />
    </svg>
  </div>
);

const PhaseHeader = ({ title }: { title: string }) => (
  <div className="flex justify-center mb-6 -mt-12 relative z-20">
    <div className="bg-red-600 text-white font-bold text-lg md:text-2xl px-6 md:px-10 py-2 rounded-full border-4 border-white shadow-md tracking-wide">
      {title}
    </div>
  </div>
);

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-red-700 via-red-800 to-red-900 p-4 md:p-8 font-sans relative overflow-x-hidden">
      {/* Decorative Hammer and Sickle Background */}
      <svg className="absolute top-[-5%] left-[-5%] w-64 h-64 md:w-96 md:h-96 text-yellow-500 opacity-10 transform -rotate-12 pointer-events-none" viewBox="0 0 100 100" fill="currentColor">
        <path d="M80.5,23.5c-4.5-4.5-11.8-4.5-16.3,0l-6.8,6.8c-1.2,1.2-1.2,3.1,0,4.3l2.2,2.2l-22.1,22.1c-6.8-6.8-17.8-6.8-24.6,0c-6.8,6.8-6.8,17.8,0,24.6c6.8,6.8,17.8,6.8,24.6,0c5.1-5.1,6.4-12.5,3.9-18.8l21.3-21.3l2.2,2.2c1.2,1.2,3.1,1.2,4.3,0l6.8-6.8C85,35.3,85,28,80.5,23.5z M33.2,79.1c-4.5,4.5-11.8,4.5-16.3,0c-4.5-4.5-4.5-11.8,0-16.3c4.5-4.5,11.8-4.5,16.3,0C37.7,67.3,37.7,74.6,33.2,79.1z"/>
        <path d="M76.2,56.8c-1.2-1.2-3.1-1.2-4.3,0L48.6,80.1c-1.2,1.2-1.2,3.1,0,4.3l4.3,4.3c1.2,1.2,3.1,1.2,4.3,0l23.3-23.3c1.2-1.2,1.2-3.1,0-4.3L76.2,56.8z"/>
      </svg>

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Header */}
        <div className="text-center mb-16 mt-4">
          <h1 className="text-3xl md:text-5xl lg:text-6xl font-black text-yellow-400 tracking-widest title-shadow">
            中国共产党发展党员工作流程图
          </h1>
        </div>

        {/* Main Content Container */}
        <div className="bg-[#fffdf0] border-4 border-red-600 rounded-3xl p-4 md:p-8 lg:p-12 shadow-2xl relative">
          
          {/* Phase 1 */}
          <div className="mb-12 relative border-b-2 border-red-200 border-dashed pb-8">
            <PhaseHeader title={flowData.phase1.title} />
            <div className="flex flex-col md:flex-row gap-4 items-stretch">
              <FlowBox data={flowData.phase1.boxes[0]} className="flex-1" />
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase1.boxes[1]} className="flex-1" />
            </div>
            {/* Down Arrow 02 -> 03 */}
            <div className="hidden md:flex justify-end pr-[20%] py-4 -mb-12">
              <BlockArrowDown />
            </div>
          </div>

          {/* Phase 2 */}
          <div className="mb-12 relative border-b-2 border-red-200 border-dashed pb-8">
            <PhaseHeader title={flowData.phase2.title} />
            <div className="flex flex-col md:flex-row gap-4 items-stretch mb-4 md:mb-8 mt-4 md:mt-0">
              <FlowBox data={flowData.phase2.boxes[2]} className="flex-1" /> {/* 05 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase2.boxes[1]} className="flex-1" /> {/* 04 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase2.boxes[0]} className="flex-1" /> {/* 03 */}
            </div>
            {/* Down Arrow 05 -> 06 */}
            <div className="hidden md:flex justify-start pl-[16%] py-2">
              <BlockArrowDown />
            </div>
            <div className="flex">
              <FlowBox data={flowData.phase2.boxes[3]} className="w-full" /> {/* 06 */}
            </div>
            {/* Down Arrow 06 -> 07 */}
            <div className="hidden md:flex justify-start pl-[16%] py-4 -mb-12">
              <BlockArrowDown />
            </div>
          </div>

          {/* Phase 3 */}
          <div className="mb-12 relative border-b-2 border-red-200 border-dashed pb-8">
            <PhaseHeader title={flowData.phase3.title} />
            <div className="flex flex-col md:flex-row gap-4 items-stretch mb-4 md:mb-8 mt-4 md:mt-0">
              <FlowBox data={flowData.phase3.boxes[0]} className="flex-1" /> {/* 07 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase3.boxes[1]} className="flex-1" /> {/* 08 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase3.boxes[2]} className="flex-1" /> {/* 09 */}
            </div>
            {/* Down Arrow 09 -> 10 */}
            <div className="hidden md:flex justify-end pr-[16%] py-2">
              <BlockArrowDown />
            </div>
            <div className="flex flex-col md:flex-row gap-4 items-stretch">
              <div className="w-full md:w-1/3 flex">
                <FlowBox data={flowData.phase3.boxes[4]} className="w-full" /> {/* 11 */}
              </div>
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <div className="w-full md:w-2/3 flex">
                <FlowBox data={flowData.phase3.boxes[3]} className="w-full" /> {/* 10 */}
              </div>
            </div>
            {/* Down Arrow 11 -> 12 */}
            <div className="hidden md:flex justify-start pl-[15%] py-4 -mb-12">
              <BlockArrowDown />
            </div>
          </div>

          {/* Phase 4 */}
          <div className="mb-12 relative border-b-2 border-red-200 border-dashed pb-8">
            <PhaseHeader title={flowData.phase4.title} />
            <div className="flex flex-col md:flex-row gap-2 lg:gap-4 items-stretch mb-4 md:mb-8 mt-4 md:mt-0">
              <FlowBox data={flowData.phase4.boxes[0]} className="flex-1" /> {/* 12 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase4.boxes[1]} className="flex-1" /> {/* 13 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase4.boxes[2]} className="flex-1" /> {/* 14 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase4.boxes[3]} className="flex-1" /> {/* 15 */}
            </div>
            {/* Down Arrow 15 -> 16 */}
            <div className="hidden md:flex justify-end pr-[12%] py-2">
              <BlockArrowDown />
            </div>
            <div className="flex flex-col md:flex-row gap-4 items-stretch">
              <FlowBox data={flowData.phase4.boxes[6]} className="flex-1" /> {/* 18 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase4.boxes[5]} className="flex-1" /> {/* 17 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase4.boxes[4]} className="flex-1" /> {/* 16 */}
            </div>
            {/* Down Arrow 18 -> 19 */}
            <div className="hidden md:flex justify-start pl-[15%] py-4 -mb-12">
              <BlockArrowDown />
            </div>
          </div>

          {/* Phase 5 */}
          <div className="relative pb-4">
            <PhaseHeader title={flowData.phase5.title} />
            <div className="flex flex-col md:flex-row gap-2 lg:gap-4 items-stretch mb-4 md:mb-8 mt-4 md:mt-0">
              <FlowBox data={flowData.phase5.boxes[0]} className="flex-1" /> {/* 19 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase5.boxes[1]} className="flex-1" /> {/* 20 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase5.boxes[2]} className="flex-1" /> {/* 21 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowRight /></div>
              <FlowBox data={flowData.phase5.boxes[3]} className="flex-1" /> {/* 22 */}
            </div>
            {/* Down Arrow 22 -> 23 */}
            <div className="hidden md:flex justify-end pr-[12%] py-2">
              <BlockArrowDown />
            </div>
            <div className="flex flex-col md:flex-row gap-4 items-stretch">
              <FlowBox data={flowData.phase5.boxes[6]} className="flex-1" /> {/* 25 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase5.boxes[5]} className="flex-1" /> {/* 24 */}
              <div className="hidden md:flex items-center justify-center"><BlockArrowLeft /></div>
              <FlowBox data={flowData.phase5.boxes[4]} className="flex-1" /> {/* 23 */}
            </div>
          </div>

        </div>

        {/* Footer */}
        <div className="text-center mt-12 text-yellow-400 font-bold text-xl md:text-2xl tracking-widest flex items-center justify-center gap-4">
          <svg className="w-8 h-8 fill-current" viewBox="0 0 100 100">
             <path d="M80.5,23.5c-4.5-4.5-11.8-4.5-16.3,0l-6.8,6.8c-1.2,1.2-1.2,3.1,0,4.3l2.2,2.2l-22.1,22.1c-6.8-6.8-17.8-6.8-24.6,0c-6.8,6.8-6.8,17.8,0,24.6c6.8,6.8,17.8,6.8,24.6,0c5.1-5.1,6.4-12.5,3.9-18.8l21.3-21.3l2.2,2.2c1.2,1.2,3.1,1.2,4.3,0l6.8-6.8C85,35.3,85,28,80.5,23.5z M33.2,79.1c-4.5,4.5-11.8,4.5-16.3,0c-4.5-4.5-4.5-11.8,0-16.3c4.5-4.5,11.8-4.5,16.3,0C37.7,67.3,37.7,74.6,33.2,79.1z"/>
             <path d="M76.2,56.8c-1.2-1.2-3.1-1.2-4.3,0L48.6,80.1c-1.2,1.2-1.2,3.1,0,4.3l4.3,4.3c1.2,1.2,3.1,1.2,4.3,0l23.3-23.3c1.2-1.2,1.2-3.1,0-4.3L76.2,56.8z"/>
          </svg>
          中共XXX市XXXXXXXX委员会 宣
        </div>
      </div>
    </div>
  );
}
