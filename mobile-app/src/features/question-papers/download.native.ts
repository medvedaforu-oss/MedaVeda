import { withDeadline } from '../../utils/deadline';
import * as FileSystem from 'expo-file-system/legacy';
import { Platform } from 'react-native';
import ReactNativeBlobUtil from 'react-native-blob-util';
let pickerOpen = false;
/** Export only free Question Papers; never enters Notes or the Downloads subsystem. */
export async function downloadPaper(url: string, id: string, isCurrent: () => boolean, signal?: AbortSignal): Promise<string> {
  let active = true;
  const check = () => { if (!active || signal?.aborted || !isCurrent()) throw new Error('Account or course changed. Download cancelled.'); };
  const remove = (uri: string) => FileSystem.deleteAsync(uri,{idempotent:true}).catch(()=>{});
  const stage = <T,>(operation: () => Promise<T>, ms = 15000, message = 'File export timed out. Retry.', late?: (value: T) => void) =>
    withDeadline(() => operation().then(value => { if (!active || signal?.aborted || !isCurrent()) late?.(value); return value; }), ms, message, signal);
  check();
  if (pickerOpen) throw new Error('Finish or dismiss the open folder picker before retrying.');
  if (!FileSystem.cacheDirectory) throw new Error('Download storage is unavailable.');
  const filename = `question-paper-${id}-${Date.now()}-${Math.random().toString(36).slice(2)}.pdf`;
  const temporary = `${FileSystem.cacheDirectory}${filename}`;
  let retainForMenu = false;
  let destination: string | undefined;
  let completed = false;
  try {
    const task = FileSystem.createDownloadResumable(url,temporary,{});
    const cancel = () => { void task.cancelAsync().catch(()=>{}).finally(()=>remove(temporary)); };
    const response = await withDeadline(async abort => {
      abort.addEventListener('abort', cancel, {once:true});
      try { return await task.downloadAsync(); }
      finally { abort.removeEventListener('abort', cancel); if (abort.aborted || !isCurrent()) void remove(temporary); }
    }, 45000, 'PDF download timed out. Check your connection and retry.', signal);
    if (!response) throw new Error('Download cancelled.');
    check();
    if (response.status !== 200) throw new Error('PDF download failed or the link expired. Retry with a fresh link.');
    const headers = Object.fromEntries(Object.entries(response.headers ?? {}).map(([key,value]) => [key.toLowerCase(),value]));
    const info = await stage(() => FileSystem.getInfoAsync(temporary));
    check();
    const declared = headers['content-length'];
    if (headers['content-type']?.split(';')[0].trim().toLowerCase() !== 'application/pdf' ||
        !info.exists || info.isDirectory || !Number.isSafeInteger(info.size) || info.size < 5 || info.size > 50*1024*1024 ||
        (declared !== undefined && (!/^\d+$/.test(declared) || Number(declared) !== info.size))) {
      throw new Error('The downloaded file is not a valid Question Paper PDF.');
    }
    const signature = await stage(() => FileSystem.readAsStringAsync(temporary, {
      encoding:FileSystem.EncodingType.Base64,position:0,length:5,
    }));
    check();
    if (signature !== 'JVBERi0=') throw new Error('The downloaded file is not a valid Question Paper PDF.');
    if (Platform.OS === 'android') {
      pickerOpen = true;
      const access = await stage(() => FileSystem.StorageAccessFramework.requestDirectoryPermissionsAsync().finally(()=>{pickerOpen=false;}), 120000, 'Folder selection timed out. Dismiss the picker and retry.');
      check();
      if (!access.granted) return 'Download cancelled.';
      const base64 = await stage(() => FileSystem.readAsStringAsync(temporary,{encoding:FileSystem.EncodingType.Base64}));
      check();
      destination = await stage(() => FileSystem.StorageAccessFramework.createFileAsync(access.directoryUri,filename,'application/pdf'), 15000, 'Could not create the PDF file in time. Retry.', uri => { void remove(uri); });
      check();
      await stage(() => FileSystem.writeAsStringAsync(destination!,base64,{encoding:FileSystem.EncodingType.Base64}), 30000, "Saving the PDF timed out. Retry.", () => { if (destination) void remove(destination); });
      check();
      completed = true;
      return 'PDF saved to the folder you selected.';
    }
    if (Platform.OS === 'ios') {
      check();
      ReactNativeBlobUtil.ios.presentOptionsMenu(temporary.replace(/^file:\/\//,''));
      // iOS reads the file asynchronously while its export menu remains open.
      retainForMenu = true;
      return 'PDF ready. Use the menu to save or share it.';
    }
    throw new Error('PDF downloads are supported on Android, iOS and web.');
  } finally {
    active = false;
    if (destination && !completed) void remove(destination);
    if (!retainForMenu) void remove(temporary);
  }
}
