const assert=require('node:assert/strict');
const {harness,load,jsx,nodes,tick}=require('./ui-harness.cjs');
function fixture(failures=[]) {
 const h=harness(),fail=new Set(failures),calls={},listeners=new Set();let slow=null;
 const read=async(name,value)=>{calls[name]=(calls[name]||0)+1;if(slow?.name===name)return slow.promise;if(fail.has(name+'-undefined'))throw undefined;if(fail.has(name))throw Error('synthetic unavailable');return value;};
 const auth={getCurrentUser:()=>({id:'owner'}),getAuthEpoch:()=>1,getCurrentUserDisplayName:()=> 'Student',subscribeAuthUser:fn=>{listeners.add(fn);return()=>listeners.delete(fn)}};
 const course={getCourseYear:()=>({status:'ready',courseId:'bams',yearId:'y'}),subscribeCourseYear:()=>()=>{},needsCourseYearSelection:()=>false};
 const resource=load('mobile-app/src/hooks/useDashboardResource.ts',{react:h.react,'../services/authState':auth,'../services/courseState':course,'../utils/logger':{logError(){}}});
 const noop=async()=>{};
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':{AppState:{addEventListener:()=>({remove(){}})},...Object.fromEntries(['View','Text','ScrollView','RefreshControl','TouchableOpacity','FlatList','ActivityIndicator'].map(n=>[n,n])),StyleSheet:{create:x=>x},Platform:{OS:'android'}},'@react-navigation/native':{useNavigation:()=>({}),useFocusEffect:fn=>h.react.useEffect(fn,[fn])},
 '../../services/yearsService':{fetchYears:()=>read('years',[{id:'y',title:'Year'}])},'../../services/productsService':{fetchProductsByYear:()=>read('products',[])},'../../services/purchasesService':{},
 '../../services/notificationsService':{fetchNotifications:opts=>{assert.equal(opts.strict,true);return read('notifications',[])},getUnreadNotificationCount:opts=>{assert.equal(opts.strict,true);return read('unread',0)}},
 '../../services/chaptersService':{fetchLatestChapters:()=>read('latest',[]),selectRecommendedChapters:()=>[],fetchRecommendationCandidates:()=>read('recommended',[])},
 '../../utils/recentActivity':{getRecentChapters:(_,strict)=>{assert.equal(strict,true);return read('recent',[])}},
 '../../hooks/useQuizStats':{__esModule:true,default:()=>({totalAttempts:0,averagePercentage:0,loading:false,refresh:noop})},'../../hooks/usePurchases':{__esModule:true,default:()=>({ownedScopes:[],isOwned:()=>false,refresh:noop})},'../../hooks/usePurchase':{__esModule:true,default:()=>({})},'../../hooks/useCourseYear':{__esModule:true,default:()=>({ready:true,courseId:'bams',yearId:'y'})},
 '../../hooks/usePurchaseResource':{__esModule:true,default:()=>({value:[],refresh:noop})},'../../hooks/useDashboardResource':{__esModule:true,...resource},'../../services/courseState':course,'../../services/authState':auth,
 '../../services/analyticsService':{logAppOpen(){}},'../../services/referralsService':{applyPendingReferralCode:async()=>null},'../../utils/logger':{logError(){}}};
 for(const name of ['SectionFeedback','PurchaseOwnershipStatus','YearCard','HomeHeader','StudentProfileCard','ContinueLearningCard','DailyQuoteCard','SectionHeader','NotificationRow','MiniChapterCard','BottomNav','StaggerItem','ProductCard','ProductPosterCard','FeatureCard'])mocks['../../components/'+name]={__esModule:true,default:name};
 mocks['../../components/Skeleton']={SkeletonBlock:'SkeletonBlock',SkeletonCardRow:'SkeletonCardRow',SkeletonStrip:'SkeletonStrip'};
 for(const [file,key]of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']])mocks['../../theme/'+file]={[key]:{}};
 const Home=load('mobile-app/src/screens/home/HomeScreen.tsx',mocks).default;
 const render=()=>h.render(Home),settle=async()=>{for(let i=0;i<4;i++){render();await tick();}return render()};
 return {render,settle,fail,calls,setSlow:value=>slow=value,feedback:()=>nodes(render()).filter(n=>n.type==='SectionFeedback'),close(){h.unmount();assert.equal(listeners.size,0)}};
}
(async()=>{
 let cases=0,f=fixture(['years','products','latest','recommended','notifications','unread','recent']);await f.settle();
 assert.equal(f.feedback().length,6,'All failed/dependent sections explain unavailability');
 for(const empty of ['No new updates','No year-wise Notes','No notifications yet','tailor picks'])assert(!JSON.stringify(f.render()).includes(empty));f.close();cases++;
 f=fixture(['latest']);await f.settle();assert.equal(f.feedback().length,1);assert.equal(f.feedback()[0].props.title,'Latest Updates');assert(nodes(f.render()).some(n=>n.type==='YearCard'));const before=f.calls.years;f.fail.delete('latest');await f.feedback()[0].props.onRetry();await f.settle();assert.equal(f.feedback().length,0);assert.equal(f.calls.years,before,'Section retry does not reload other sections');f.close();cases++;
 f=fixture();await f.settle();assert.equal(f.feedback().length,0);for(const text of ['No new updates','No year-wise Notes','No notifications yet'])assert(JSON.stringify(f.render()).includes(text));f.close();cases++;
 f=fixture();await f.settle();let resolve;f.setSlow({name:'years',promise:new Promise(r=>resolve=r)});const refresh=nodes(f.render()).find(n=>n.type==='ScrollView').props.refreshControl;refresh.props.onRefresh();assert(nodes(f.render()).some(n=>n.type==='YearCard'),'Retain confirmed content during refresh');assert.equal(nodes(f.render()).find(n=>n.type==='ScrollView').props.refreshControl.props.refreshing,true);resolve([{id:'y',title:'Refreshed'}]);await f.settle();assert.equal(nodes(f.render()).find(n=>n.type==='ScrollView').props.refreshControl.props.refreshing,false);f.close();cases++;
 f=fixture();await f.settle();f.fail.add('years');nodes(f.render()).find(n=>n.type==='ScrollView').props.refreshControl.props.onRefresh();await f.settle();assert(nodes(f.render()).some(n=>n.type==='YearCard'));assert(f.feedback().some(n=>n.props.title==='Academic years'));f.close();cases++;
 f=fixture(['latest-undefined']);await f.settle();assert.equal(f.feedback().length,1,'An undefined rejection must still produce a visible section error');f.close();cases++;
 console.log(`PASS ${cases} Home complete failure, partial failure/independent retry, empty success, slow refresh and retained-data error scenarios`);
})().catch(e=>{console.error(e);process.exitCode=1});
