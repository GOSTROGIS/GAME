import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {marchArt,marchArtRecords} from './march-roster.mjs';
import firstStudies from '../../site/march-roster/first-study-hashes.json' with {type:'json'};
import reviews from '../../site/march-roster/model-reviews.json' with {type:'json'};

import actionReviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};

export async function verifyMarchReviewImages(root) {
  const hash = async path => createHash('sha256').update(await readFile(resolve(root,path))).digest('hex');
  for (const [key,review] of Object.entries({...reviews,...actionReviews})) {
    const id = key.split('/')[1];
    const sheet = 'site/model-catalog/views/'+key.replace('/','-')+'.webp';
    if (await hash(sheet)!==review.sheetSha256 || await hash(actionReviews[key]?.portrait ?? marchArt(id))!==review.portraitSha256)
      throw Error('Portrait or model sheet changed since visual review: '+key);
  }
}

export function marchModelCaption(key, model) {
  const art = marchArtRecords[key.split('/')[1]];
  if (!art && !actionReviews[key]) return null;
  const review = reviews[key] ?? actionReviews[key];
  if (!review && firstStudies[key] === model.sha256) return 'Initial Blender blockout · sculpt in revision';
  const views = ['study','side','rear','combat'].map(view => review?.views?.[view]);
  if (review?.sha256 !== model.sha256 || (art && review.portraitSha256 !== art.sha256) ||
      !review.silhouette?.trim() || !review.rear?.trim() || !model.webgl ||
      new Set(views).size !== 4 || views.some(hash => !/^[a-f0-9]{64}$/.test(hash))) {
    throw Error('Missing matching portrait, four-angle review or browser pose check for '+key);
  }
  return 'Blender sculpt · front view';
}
