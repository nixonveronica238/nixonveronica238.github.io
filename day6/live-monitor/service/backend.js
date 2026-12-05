export async function check_room(input, ctx) {
  const { platform, room } = input;
  if (!/^\d{1,22}$/.test(room) || !['bilibili', 'douyin'].includes(platform)) {
    return { state: '未知', reason: '房间号或平台有误' };
  }
  const bili = platform === 'bilibili';
  const path = bili
    ? 'https://api.live.bilibili.com/room/v1/Room/room_init?id=' + room
    : 'https://live.douyin.com/webcast/room/web/enter/?aid=6383&device_platform=web&live_id=1&web_rid=' + room;
  try {
    const response = await ctx.http.request({method:'GET', url:path, headers:{accept:'application/json',
      'user-agent':'Mozilla/5.0', referer:bili ? 'https://live.bilibili.com/' : 'https://live.douyin.com/'}});
    if (response.status !== 200) return {state:'未知',reason:'平台响应 HTTP '+response.status};
    const payload = JSON.parse(response.body);
    const data = bili ? payload.data : payload.data?.data?.[0];
    if ((bili ? payload.code : payload.status_code) !== 0 || !data) return {state:'未知',reason:'平台未提供该房间的状态'};
    const status = bili ? data.live_status : data.status;
    let state = '未知';
    if (bili) state = ({0:'未开播',1:'直播中',2:'轮播中'})[status] || '未知';
    else state = ({2:'直播中',4:'未开播'})[status] || '未知';
    return {state, reason:state === '未知' ? '平台状态未识别' : '来自直播平台', title:String(data.title || '').slice(0,100)};
  } catch {
    return {state:'未知',reason:'平台暂未返回可读取的状态，点击房间可核对'};
  }
}
