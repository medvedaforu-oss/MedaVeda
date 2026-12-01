const assert = require('node:assert/strict');
const {load,harness,jsx,nodes,tick} = require('./ui-harness.cjs');
const purchases = load('mobile-app/src/services/purchasesService.ts', {'./authState':{},'../repositories/purchasesRepository':{}});
let requests=0;
const service = load('mobile-app/src/services/chaptersService.ts', {
 '../utils/localCache':{},'../repositories/chaptersRepository':{getActiveChapters:async(max,course)=>{requests++;assert.equal(max,30);assert.equal(course,'c');return []}},
 '../utils/logger':{},'../config/paymentProvider':{},'./purchasesService':purchases,
});
const chapter=(id,extra={})=>({id,active:true,courseId:'c',yearId:'y',subjectId:'s',title:id,...extra});
const scope=(scope,extra={})=>({scope,status:'success',courseId:'c',...extra});
const candidates=[chapter('a'),chapter('a'),chapter('b',{subjectId:'s2',yearId:'y2'}),chapter('x',{courseId:'other'}),chapter('inactive',{active:false})];
const select=(owned=[],rows=candidates)=>Array.from(service.selectRecommendedChapters(rows,owned,'y',6,'c'),r=>r.id);
(async()=>{
 let checks=0;
 assert.deepEqual(select(),['a','b']);checks++;
 for(const owned of [scope('chapter',{chapterId:'a'}),scope('subject',{subjectId:'s'}),scope('year',{yearId:'y'}),scope('bundle',{yearIds:['y']})]){assert.deepEqual(select([owned]),['b']);checks++;}
 assert.deepEqual(select([scope('year',{yearId:'y',status:'refunded'})]),['a','b']);checks++;
 assert.deepEqual(select([scope('year',{yearId:'y',courseId:'other'})]),['a','b']);checks++;
 assert.deepEqual(select([scope('bundle',{yearIds:['y','y2']})]),[]);checks++;
 assert.deepEqual(select([],[]),[]);checks++;
 assert.deepEqual(Array.from(service.selectRecommendedChapters([chapter('b',{yearId:'y2'}),chapter('a')],[],'y',1,'c'),r=>r.id),['a']);checks++;
 await service.fetchRecommendationCandidates('c');assert.equal(requests,1);checks++;
 console.log(`PASS ${checks} recommendation empty/populated ownership, four scopes, revoked/cross-course, duplicate, bounded-query and empty-success checks`);

 const h=harness(),authListeners=new Set();let uid='A',epoch=0,ownership=[],ownershipError=null,loading=false,catalogError=false,reads=0,resolve;
 const auth={getCurrentUser:()=>uid?{id:uid}:null,getAuthEpoch:()=>epoch,getCurrentUserDisplayName:()=>uid,subscribeAuthUser:fn=>{authListeners.add(fn);return()=>authListeners.delete(fn)}};
 const course={getCourseYear:()=>({status:'ready',courseId:'c',yearId:'y'}),subscribeCourseYear:()=>()=>{},needsCourseYearSelection:()=>false};
 const resource=load('mobile-app/src/hooks/useDashboardResource.ts',{react:h.react,'../services/authState':auth,'../services/courseState':course,'../utils/logger':{logError(){}}});
 const noop=async()=>{};let refreshOwnership=0; const refresh=async()=>{refreshOwnership++;ownershipError=null;loading=false};
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':{AppState:{addEventListener:()=>({remove(){}})},...Object.fromEntries(['View','Text','ScrollView','RefreshControl','TouchableOpacity','FlatList','ActivityIndicator'].map(n=>[n,n])),StyleSheet:{create:x=>x},Platform:{OS:'android'}},
 '@react-navigation/native':{useNavigation:()=>({}),useFocusEffect:fn=>h.react.useEffect(fn,[fn])},
 '../../services/yearsService':{fetchYears:async()=>[]},'../../services/productsService':{},'../../services/purchasesService':{},
 '../../services/notificationsService':{fetchNotifications:async()=>[],getUnreadNotificationCount:async()=>0},
 '../../services/chaptersService':{selectRecommendedChapters:service.selectRecommendedChapters,fetchLatestChapters:async()=>[chapter('latest')],fetchRecommendationCandidates:async()=>{reads++;if(catalogError)throw Error('offline');if(uid==='slow')return new Promise(r=>resolve=r);return candidates}},
 '../../utils/recentActivity':{getRecentChapters:async()=>[]},'../../hooks/useQuizStats':{__esModule:true,default:()=>({totalAttempts:0,averagePercentage:0,refresh:noop})},
 '../../hooks/usePurchases':{__esModule:true,default:()=>({ownedScopes:ownership,isOwned:()=>false,loading,error:ownershipError,refresh})},
 '../../hooks/usePurchase':{__esModule:true,default:()=>({})},'../../hooks/useCourseYear':{__esModule:true,default:()=>({ready:true,courseId:'c',yearId:'y'})},
 '../../hooks/usePurchaseResource':{__esModule:true,default:()=>({value:[],refresh:noop})},'../../hooks/useDashboardResource':{__esModule:true,...resource},'../../services/courseState':course,'../../services/authState':auth,
 '../../services/analyticsService':{logAppOpen(){}},'../../services/referralsService':{applyPendingReferralCode:async()=>null},'../../utils/logger':{logError(){}}};
 for(const name of ['SectionFeedback','PurchaseOwnershipStatus','YearCard','HomeHeader','StudentProfileCard','ContinueLearningCard','DailyQuoteCard','SectionHeader','NotificationRow','MiniChapterCard','BottomNav','StaggerItem','ProductCard','ProductPosterCard','FeatureCard'])mocks['../../components/'+name]={__esModule:true,default:name};
 mocks['../../components/Skeleton']={SkeletonBlock:'SkeletonBlock',SkeletonCardRow:'SkeletonCardRow',SkeletonStrip:'SkeletonStrip'};
 for(const [file,key]of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']])mocks['../../theme/'+file]={[key]:{}};
 const Home=load('mobile-app/src/screens/home/HomeScreen.tsx',mocks).default;
 const render=()=>h.render(Home),settle=async()=>{for(let i=0;i<3;i++){render();await tick()}return render()};
 const suggestions=()=>nodes(render()).filter(n=>n.type==='FlatList').flatMap(n=>n.props.data).filter(c=>c.id==='a'||c.id==='b').map(c=>c.id);
 await settle();assert.deepEqual(suggestions(),['a','b']);assert.doesNotMatch(JSON.stringify(render()),/admin panel|tailor picks/);
 const before=reads;ownership=[scope('year',{yearId:'y'})];render();assert.deepEqual(suggestions(),['b']);assert.equal(reads,before,'Ownership changes refilter without catalog refetch');
 loading=true;assert.deepEqual(suggestions(),[]);assert(!JSON.stringify(render()).includes('No new chapter suggestions'));
 loading=false;ownershipError='unavailable';await settle();assert.deepEqual(suggestions(),[]);assert(!JSON.stringify(render()).includes('No new chapter suggestions'));
 const refreshBefore=refreshOwnership;const feedback=nodes(render()).find(n=>n.type==='SectionFeedback'&&n.props.title==='Explore Your Course');await feedback.props.onRetry();await settle();assert.equal(refreshOwnership,refreshBefore+1);assert.deepEqual(suggestions(),['b']);
 ownership=[scope('bundle',{yearIds:['y','y2']})];assert(JSON.stringify(render()).includes('No new chapter suggestions'));
 const change=id=>{uid=id;epoch++;ownership=[];authListeners.forEach(fn=>fn());render()};
 change('slow');await tick();change('B');await settle();assert.deepEqual(suggestions(),['a','b']);resolve([chapter('old-account')]);await settle();assert.deepEqual(suggestions(),['a','b']);
 catalogError=true;nodes(render()).find(n=>n.type==='ScrollView').props.refreshControl.props.onRefresh();await settle();assert.deepEqual(suggestions(),[]);assert(!JSON.stringify(render()).includes('No new chapter suggestions'));assert(nodes(render()).some(n=>n.type==='FlatList'&&n.props.data.some(c=>c.id==='latest')),'Latest survives recommendation failure');
 change(null);await settle();assert.deepEqual(suggestions(),[]);h.unmount();assert.equal(authListeners.size,0);
 console.log('PASS actual Home ownership refilter, loading/error/empty, retry, partial failure, account switch/late response and logout');
})().catch(e=>{console.error(e);process.exitCode=1});
