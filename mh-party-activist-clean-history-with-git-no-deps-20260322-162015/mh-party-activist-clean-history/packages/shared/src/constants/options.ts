export const ETHNICITIES = [
  '汉', '蒙古', '回', '藏', '维吾尔', '苗', '彝', '壮', '布依', '朝鲜',
  '满', '侗', '瑶', '白', '土家', '哈尼', '哈萨克', '傣', '黎', '傈僳',
  '佤', '畲', '高山', '拉祜', '水', '东乡', '纳西', '景颇', '柯尔克孜', '土',
  '达斡尔', '仫佬', '羌', '布朗', '撒拉', '毛南', '仡佬', '锡伯', '阿昌', '普米',
  '塔吉克', '怒', '乌孜别克', '俄罗斯', '鄂温克', '德昂', '保安', '裕固', '京', '塔塔尔',
  '独龙', '鄂伦春', '赫哲', '门巴', '珞巴', '基诺'
] as const;

export const EDUCATION_LEVELS = [
  { label: '本科', value: 'UNDERGRADUATE' },
  { label: '硕士研究生', value: 'MASTER' },
  { label: '博士研究生', value: 'DOCTOR' },
] as const;

export const GENDERS = [
  { label: '男', value: 'MALE' },
  { label: '女', value: 'FEMALE' },
] as const;

export const PARTY_STAGES = [
  { label: '积极分子管理', value: 'ACTIVIST' },
  { label: '发展对象管理', value: 'DEVELOPMENT_TARGET' },
  { label: '预备党员管理', value: 'PROBATIONARY' },
] as const;

export const VALIDATION_STATUS = [
  { label: '通过', value: 'PASSED' },
  { label: '警告', value: 'WARNING' },
  { label: '失败', value: 'FAILED' },
] as const;

export const POSITIONS = [
  '班长', '副班长', '团支书', '学习委员', '生活委员', '文艺委员', '体育委员', '心理委员'
] as const;

export const SHANDONG_CITIES = [
  '济南', '青岛', '烟台', '潍坊', '临沂', '济宁', '泰安', '威海',
  '淄博', '枣庄', '东营', '日照', '莱芜', '德州', '聊城', '滨州', '菏泽'
] as const;

export const MAJORS = [
  '临床医学', '护理学', '药学', '医学影像学', '预防医学', '口腔医学',
  '医学检验技术', '康复治疗学', '麻醉学', '眼视光学', '中医学', '中药学',
  '生物医学工程', '卫生检验与检疫', '公共事业管理', '信息管理与信息系统'
] as const;
