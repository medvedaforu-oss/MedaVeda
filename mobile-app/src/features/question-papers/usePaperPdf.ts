import { useCallback, useEffect, useRef, useState } from 'react';
import useCourseYear from '../../hooks/useCourseYear';
import { getCourseYear, subscribeCourseYear } from '../../services/courseState';
import { useFocusEffect } from '@react-navigation/native';
import { getCurrentUser, getAuthEpoch, subscribeAuthUser } from '../../services/authState';
import { getPaperUrl } from './service';
import { downloadPaper } from './download';
import usePaperResource from './usePaperResource';
export default function usePaperPdf(paperId: string, routeCourse: string, linkRevision?: number) {
  const {courseId} = useCourseYear();
  const owner = getCurrentUser()?.id;
  const scope = `${owner}:${courseId}:${paperId}:${linkRevision ?? ""}`;
  const latest = useRef(scope);
  const downloadController = useRef<AbortController | null>(null);
  const viewerTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const exportGeneration = useRef(0);
  if (latest.current !== scope) { exportGeneration.current++; downloadController.current?.abort(); latest.current=scope; }
  const alive = useRef(true), pending = useRef(false);
  const [busy,setBusy] = useState(false), [status,setStatus] = useState(''), [downloadError,setDownloadError] = useState('');
  const [viewerError,setViewerError] = useState('');
  const invalidateExport = useCallback(() => { exportGeneration.current++; downloadController.current?.abort(); }, []);
  useFocusEffect(useCallback(() => () => invalidateExport(), [invalidateExport]));
  useEffect(() => subscribeAuthUser(invalidateExport), [invalidateExport]);
  useEffect(()=>{ alive.current=true; return ()=>{alive.current=false;invalidateExport();}; },[invalidateExport]);
  useEffect(()=>subscribeCourseYear(next=>{if(next.courseId!==routeCourse) invalidateExport();}),[routeCourse,invalidateExport]);
  useEffect(()=>{setStatus('');setDownloadError('');setViewerError('');},[scope]);
  const load=useCallback(async()=>{
    if (!courseId || routeCourse!==courseId) throw new Error('Your course changed. Go back and choose an academic year.');
    return getPaperUrl(paperId);
  },[paperId,courseId,routeCourse]);
  const resource=usePaperResource(scope,load);
  const viewerResource = useRef(resource); viewerResource.current = resource;
  useEffect(()=>{
    setViewerError('');
    if (resource.value) viewerTimer.current=setTimeout(()=>{
      if (viewerResource.current.isCurrent()) setViewerError('PDF preview timed out. Retry for a fresh link or download the paper.');
    },30000);
    return ()=>clearTimeout(viewerTimer.current);
  },[resource.value]);
  const current=()=>resource.isCurrent() && alive.current && latest.current===scope && getCurrentUser()?.id===owner && getCourseYear().courseId===routeCourse;
  async function download() {
    if (pending.current || !current()) return;
    const generation=++exportGeneration.current, epoch=getAuthEpoch();
    // Export authority survives viewer reloads and the OS folder-picker handoff.
    const exportCurrent=()=>alive.current && generation===exportGeneration.current && latest.current===scope &&
      getAuthEpoch()===epoch && getCurrentUser()?.id===owner && getCourseYear().courseId===routeCourse;
    const controller = new AbortController(); downloadController.current = controller;
    pending.current=true;setBusy(true);setStatus('');setDownloadError('');
    try {
      const url=await getPaperUrl(paperId,true,controller.signal);
      if (!exportCurrent()) return;
      const result=await downloadPaper(url,paperId,exportCurrent,controller.signal);
      if (exportCurrent()) setStatus(result);
    } catch(e) { if(exportCurrent()) setDownloadError(e instanceof Error?e.message:'Could not download the PDF.'); }
    finally {pending.current=false;if(downloadController.current===controller) downloadController.current=null;if(alive.current)setBusy(false);}
  }
  return {...resource,paperId,busy,status,download,cancelDownload:()=>{invalidateExport();setStatus('Download cancelled.');},viewerError,error:resource.error || viewerError || downloadError,
    onViewerLoaded:()=>{if(current()) clearTimeout(viewerTimer.current);},
    onViewerError:()=>{if(current()) { clearTimeout(viewerTimer.current); setViewerError('We couldn’t open this paper. Try again to request a fresh link.'); }},
    retry:()=>{if(pending.current) return;setViewerError('');setDownloadError('');resource.retry();}};
}
