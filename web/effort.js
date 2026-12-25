/* Pose-relative teaching cues shared by the WebGL and projected overlays. */
(() => {
  'use strict';
  const add = (a,b) => a.map((v,i) => v+b[i]);
  const sub = (a,b) => a.map((v,i) => v-b[i]);
  const mul = (a,n) => a.map(v => v*n);
  const dot = (a,b) => a.reduce((n,v,i) => n+v*b[i],0);
  const unit = a => mul(a,1/(Math.hypot(...a)||1));
  const mix = (a,b,t) => add(mul(a,1-t),mul(b,t));
  function axes(p) {
    const up = unit(sub(p.chest,p.pelvis));
    const side = unit(sub(p.shL,p.shR));
    const gaze = p.gazeDir || [0,0,1];
    let front = sub(gaze,mul(up,dot(gaze,up)));
    if (Math.hypot(...front)<0.001) front = [side[1]*up[2]-side[2]*up[1],side[2]*up[0]-side[0]*up[2],side[0]*up[1]-side[1]*up[0]];
    return {up,side,front:unit(front)};
  }
  const torso = (side,height,depth) => p => {
    const a=axes(p);
    return add(add(mix(p.pelvis,p.chest,height),mul(a.side,side)),mul(a.front,depth));
  };
  const joint = (name,side=0,up=0,front=0) => p => {
    const a=axes(p);
    return add(add(add(p[name],mul(a.side,side)),mul(a.up,up)),mul(a.front,front));
  };
  // Project the anatomical surface direction perpendicular to each moving bone.
  const limb = (from,to,t,depth,side=0) => p => {
    const a=axes(p), bone=unit(sub(p[to],p[from]));
    let outward=add(mul(a.front,depth),mul(a.side,side));
    outward=sub(outward,mul(bone,dot(outward,bone)));
    const radius=Math.hypot(depth,side);
    if (Math.hypot(...outward)<0.001) outward=a.side;
    return add(mix(p[from],p[to],t),mul(unit(outward),radius));
  };
  const chest=[torso(.085,.87,.13),torso(-.085,.87,.13)];
  const upperChest=[torso(.085,.98,.12),torso(-.085,.98,.12)];
  const lats=[torso(.145,.72,-.10),torso(-.145,.72,-.10)];
  const midBack=[torso(.055,.83,-.13),torso(-.055,.83,-.13)];
  const rearShoulders=[joint('shL',.015,0,-.065),joint('shR',-.015,0,-.065)];
  const shoulders=[joint('shL',.035,.015,.045),joint('shR',-.035,.015,.045)];
  const elbowErrors=[joint('elL',.045),joint('elR',-.045)];
  const waist=torso(0,.36,-.12);
  const shrug=joint('shL',0,.06,0);
  const thighs=[limb('hipL','knL',.5,.075),limb('hipR','knR',.5,.075)];
  const glutes=[joint('pelvis',.075,-.025,-.11),joint('pelvis',-.075,-.025,-.11)];
  const entry=(target,feel,wrong,fix,anchors,errors)=>({target,feel,wrong,fix,anchors,errors});
  window.EFFORT={
    kneeling_pushup:entry('胸部两侧','双手推地，感受胸部收紧','大臂横向张开，腰腹下塌','大臂斜后收，膝髋肩保持一线',chest,[waist,joint('elL',.045)]),
    smith_bench:entry('胸部中下侧','胸部收紧，把杠推起','杠落向锁骨，骨盆抬得过高','杠对准中下胸，臀部贴凳',chest,[joint('hdL',0,.02,.02),joint('pelvis',0,0,.12)]),
    incline_db_press:entry('锁骨下方的上胸','上胸收紧，向上推开','大臂横向张得过开','大臂斜向身体两侧，前臂对准哑铃',upperChest,elbowErrors),
    pec_deck_fly:entry('胸大肌','像环抱一样把双臂合拢','肩膀耸起前顶，手肘明显弯曲','肩膀放低，保持微屈肘',chest,[shrug,joint('elL',.045)]),
    low_cable_fly:entry('锁骨下方的上胸','上胸收紧，双臂从低处向上合拢','手肘弯曲，身体向后仰','躯干稳定，微屈肘沿弧线合拢',upperChest,[joint('elL',.045),waist]),
    wide_lat_pulldown:entry('腋下到背部两侧','用腋下把大臂向下夹','肩膀耸起，躯干大幅后仰','先沉肩，再让手肘向下走',lats,[shrug,waist]),
    close_lat_pulldown:entry('腋下到背部两侧','手肘沿肋骨向下拉','肩膀耸起，躯干大幅后仰','肩膀放低，保持小幅后倾',lats,[shrug,waist]),
    seated_close_row:entry('两侧肩胛骨之间','手肘向后，肩胛向中间收','上身前后大幅摇摆，手肘向外张','躯干稳定，手肘贴近身体',midBack,[waist,joint('elL',.045)]),
    seated_wide_row:entry('肩后侧与肩胛之间','大臂向两侧后拉','手肘下掉内收，肩膀耸起','手肘向两侧打开，肩膀远离耳朵',rearShoulders,[joint('elL',0,0,.045),shrug]),
    db_row:entry('工作侧腋下的背部','右手肘向髋部拉','躯干转开，工作侧肩膀抬起','胸口朝地，工作侧肩膀放低',[torso(-.14,.72,-.10)],[joint('shR',0,.06),torso(-.10,.85,-.12)]),
    smith_shoulder_press:entry('肩膀前侧与外侧','用肩膀把杠向上推','腰背反弓，肩膀耸起','肋骨收住，背部稳定贴垫',shoulders,[waist,shrug]),
    lateral_raise:entry('肩膀外侧','用手肘带动双臂向外抬','肩膀耸起，双手抬过肩线','肩膀放低，抬至肩高即可',[joint('shL',.065),joint('shR',-.065)],[shrug,joint('hdL',0,.02)]),
    face_pull:entry('肩膀后侧','向耳侧拉开，让上臂向外转','手肘下掉，手拉向胸口，身体后仰','肘保持抬起，双手向耳侧分开',rearShoulders,[joint('elL',.04),waist]),
    reverse_pec_deck:entry('肩膀后侧','用肩后侧带动双臂向外扫','肩膀耸起，肘弯曲，胸口离开垫面','胸口贴垫，微屈肘向外扫',rearShoulders,[shrug,joint('elL',.045)]),
    triceps_pushdown:entry('上臂后侧','上臂后侧收紧，把手肘伸开','手肘前移外张，身体前压','大臂贴近身体，只让前臂转动',[limb('shL','elL',.5,-.05),limb('shR','elR',.5,-.05)],elbowErrors),
    db_bicep_curl:entry('上臂前侧','上臂前侧收紧，前臂向肩靠近','身体后仰，手肘向前冲','躯干不晃，手肘留在身体两侧',[limb('shL','elL',.5,.05),limb('shR','elR',.5,.05)],[waist,joint('elL',0,0,.045)]),
    hammer_curl:entry('上臂外前侧与前臂','掌心相对，把哑铃向肩侧提','身体后仰，手肘向前冲','掌心相对，躯干和大臂稳定',[limb('shL','elL',.55,.04,.025),limb('elL','hdL',.35,.03,.025)],[waist,joint('elL',0,0,.045)]),
    squat:entry('大腿前侧与臀部','脚掌压地，用腿和臀站起','膝盖内扣，身体过度前倾，脚跟抬起','膝盖对准脚尖，脚掌踩稳',[thighs[0],glutes[0]],[joint('knL',0,0,.075),joint('knR',0,0,.075)]),
    leg_extension:entry('大腿前侧','大腿前侧收紧，把小腿抬直','屁股离开坐垫，上身后仰','髋部贴垫，只绕膝关节伸腿',thighs,[joint('pelvis',0,.08,-.04)]),
    leg_curl:entry('大腿后侧','大腿后侧收紧，把脚跟勾向臀部','骨盆抬起，屁股离开垫面','骨盆压住垫面，再勾脚跟',[limb('hipL','knL',.5,-.075),limb('hipR','knR',.5,-.075)],[joint('pelvis',0,0,-.12)]),
    glute_bridge:entry('臀部','脚跟压地，夹紧臀部抬髋','髋部顶得过高，腰部反弓','收住肋骨，肩髋膝成线就停',glutes,[torso(0,.45,.12)]),
    standing_calf_raise:entry('小腿后侧','前脚掌压稳，小腿收紧抬脚跟','屈膝借力，脚跟只走小幅度','膝盖稳定，脚跟慢降到舒适处再抬高',[limb('knL','ftL',.42,-.06),limb('knR','ftR',.42,-.06)],[joint('knL',0,0,.07),joint('ftL',0,0,-.06)])
  };
})();
