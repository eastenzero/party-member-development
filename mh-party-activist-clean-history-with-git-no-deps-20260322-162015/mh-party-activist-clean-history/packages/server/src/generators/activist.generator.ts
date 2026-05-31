import { validateBusinessRules } from '@mh/shared';

const APPROVAL_STATUSES = ['DRAFT', 'PENDING', 'APPROVED', 'RETURNED'] as const;

const SURNAMES = ['王', '李', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '林', '罗', '郑'];
const GIVEN_NAMES_MALE = ['伟', '强', '磊', '军', '勇', '杰', '涛', '明', '辉', '鹏', '浩', '宇', '俊', '波', '刚'];
const GIVEN_NAMES_FEMALE = ['芳', '娜', '敏', '静', '丽', '艳', '霞', '秀', '娟', '英', '华', '慧', '婷', '雪', '琳'];
const MAJORS = ['临床医学', '护理学', '药学', '医学影像学', '预防医学', '口腔医学', '医学检验技术', '康复治疗学', '麻醉学', '眼视光学'];
const CITIES = ['济南', '青岛', '烟台', '潍坊', '临沂', '济宁', '泰安', '威海', '淄博', '枣庄', '东营', '日照', '德州', '聊城', '滨州', '菏泽'];
const POSITIONS = ['班长', '副班长', '团支书', '学习委员', '生活委员', '文艺委员', '体育委员', null, null, null, null, null];
const MINORITIES = ['蒙古', '回', '藏', '维吾尔', '苗', '彝', '壮', '满', '朝鲜', '土家'];

function randomInt(min: number, max: number): number {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function randomChoice<T>(arr: readonly T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

function randomDate(start: Date, end: Date): Date {
  const time = start.getTime() + Math.random() * (end.getTime() - start.getTime());
  return new Date(time);
}

function addMonths(date: Date, months: number): Date {
  const d = new Date(date);
  d.setMonth(d.getMonth() + months);
  return d;
}

function normalRandom(mean: number, stdDev: number): number {
  let u = 0, v = 0;
  while (u === 0) u = Math.random();
  while (v === 0) v = Math.random();
  const num = Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
  return num * stdDev + mean;
}

interface GeneratedActivist {
  stage: string;
  name: string;
  gender: string;
  birthDate: Date;
  ethnicity: string;
  nativePlace: string;
  major: string;
  grade: number;
  classNo: string;
  educationLevel: string;
  position: string | null;
  applicationDate: Date;
  activistDate: Date;
  trainingScore: number | null;
  ageAtApplication: number;
  monthsToActivist: number;
  validationStatus: string;
  validationMessages: string;
  approvalStatus: string;
}

function generateOne(stage: string): GeneratedActivist {
  const gender = Math.random() > 0.4 ? 'FEMALE' : 'MALE';
  const givenNames = gender === 'MALE' ? GIVEN_NAMES_MALE : GIVEN_NAMES_FEMALE;
  const name = randomChoice(SURNAMES) + randomChoice(givenNames) + (Math.random() > 0.5 ? randomChoice(givenNames) : '');
  
  const currentYear = new Date().getFullYear();
  const grade = randomInt(currentYear - 4, currentYear);
  const birthYear = grade - randomInt(18, 22);
  const birthDate = randomDate(new Date(birthYear, 0, 1), new Date(birthYear, 11, 31));
  
  const enrollDate = new Date(grade, 8, 1);
  const applicationDate = addMonths(enrollDate, randomInt(3, 18));
  const activistDate = addMonths(applicationDate, randomInt(2, 6));

  const educationLevel = Math.random() < 0.7 ? 'UNDERGRADUATE' : (Math.random() < 0.85 ? 'MASTER' : 'DOCTOR');
  const ethnicity = Math.random() > 0.1 ? '汉' : randomChoice(MINORITIES);
  const position = randomChoice(POSITIONS);
  const trainingScore = Math.round(Math.min(100, Math.max(60, normalRandom(80, 8))));

  const validation = validateBusinessRules({
    birthDate,
    applicationDate,
    activistDate,
    grade,
  });

  return {
    stage,
    name,
    gender,
    birthDate,
    ethnicity,
    nativePlace: `山东${randomChoice(CITIES)}`,
    major: randomChoice(MAJORS),
    grade,
    classNo: String(randomInt(1, 10)),
    educationLevel,
    position,
    applicationDate,
    activistDate,
    trainingScore,
    ageAtApplication: validation.ageAtApplication,
    monthsToActivist: validation.monthsToActivist,
    validationStatus: validation.status,
    validationMessages: JSON.stringify(validation.messages),
    approvalStatus: randomChoice(APPROVAL_STATUSES),
  };
}

export function generateActivists(count: number, stage: string): GeneratedActivist[] {
  return Array.from({ length: count }, () => generateOne(stage));
}
