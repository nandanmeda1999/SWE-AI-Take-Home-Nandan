### Example 1

Input:
```
What is the primary challenge addressed by the introduction of the Linked WikiText-2 dataset?
```

Output:
```
{
  "answer": "The primary challenge addressed by the introduction of the Linked WikiText-2 dataset is the need for language models to refer to external sources of information as they generate factual text, due to their inability to generate coherent and accurate facts without such reference. [1], [3] The dataset addresses this by providing articles linked to a knowledge graph, allowing models trained on Linked WikiText-2 to be compared to those trained on the original WikiText-2 corpus.",
  "citations": [
    {
      "citation_id": "1",
      "document_name": "P19-1598.pdf",
      "page_number": 5,
      "quote": "d a few times (less than 5 on average, with a long tail), and with more than thousand different relations. Thus it is clear that regular language models would not be able to generate factual text, and there is a need for language models to be able to refer to external sources of information. Differences from WikiText-2 Although our dataset is designed to closely replicate WikiText-2, there are some differences that prevent direct com- parison. Firstly, there are minor variations in text across articles due to edits between download dates. Secondly, according to correspondence with Merity et al. (2017), WikiText-2 was collected by querying the Wikipedia Text API. Because this API discards useful annotation information (e.g. article links), Linked WikiText-2 instead was created by directly from the article HTML."
    },
    {
      "citation_id": "3",
      "document_name": "P19-1598.pdf",
      "page_number": 4,
      "quote": "uage mod- els is that training data is hard to obtain. Standard language modeling corpora consist only of text, and thus are unable to describe which entities or facts each token is referring to. In contrast, while relation extraction datasets link text to a knowledge graph, the text is made up of disjoint sentences that do not provide sufﬁcient context to train a pow- erful language model. Our goals are much more aligned to the data-to-text task (Ahn et al., 2016; Lebret et al., 2016; Wiseman et al., 2017; Yang et al., 2017; Gardent et al., 2017; Ferreira et al., 2018), where a small table-sized KB is provided to generate a short piece of text; we are interested in language models that dynamically decide the facts to incorporate from the knowledge graph, guided by the discourse. For these reasons we introduce the Linked WikiText-2 dataset, consisting of (approximately) the same articles appearing in the WikiText-2 lan- guage modeling corpus, but linked to the Wiki- data (Vrandeˇci´c a"
    }
  ]
}
```

### Example 2
Input:
```
What datasets were used for pretraining the models in the document D19-1539.pdf?
```

Output:
```
{
  "answer": "The model in D19-1539.pdf was pretrained on News Crawl data, BooksCorpus + Wikipedia, and WMT 2018.",
  "citations": [
    {
      "citation_id": "4",
      "document_name": "D19-1539.pdf",
      "page_number": 4,
      "quote": "ept §6.4. News Crawl. We use up to 4.5B words of En- glish news web data distributed as part of WMT 2018 (Bojar et al., 2018). BooksCorpus + Wikipedia. This is similar to the training data used by BERT which comprises the BooksCorpus (Zhu et al., 2015) of about 800M words plus English Wikipedia data of 2.5B words. 5.2 Pretraining hyper-parameters We adapt the transformer implementation avail- able in the fairseq toolkit to our two tower archi- tecture (Ott et al., 2019). For hyper-parameter and optimization choices we mostly follow Baevski and Auli (2018). Our experiments consider three model sizes shown in Table 1: There are two CNN input models in a base and large conﬁguration as well as a Byte-Pair-Encoding based model (BPE; Sennrich et al., 2016). The CNN models have un- constrained input vocabulary, and an output vo- cabulary limited to 1M most common types for the large model, and 700K most common types for the base model. CNN models use an adap- tive softmax in the output: the h"
    },
    {
      "citation_id": "2",
      "document_name": "D19-1539.pdf",
      "page_number": 2,
      "quote": "016) follow a similar approach to ours by predicting the center word but their architecture is based on LSTMs and we include the center word when we actually ﬁne-tune on downstream tasks. BERT tailors pretraining to capture dependen- cies between sentences via a next sentence predic- tion task as well as by constructing training exam- ples of sentence-pairs with input markers that dis- tinguish between tokens of the two sentences. Our model is trained similarly to a classical language model since we do not adapt the training exam- ples to resemble the end task data and we do not solve a denoising task during training. Finally, BERT as well as Radford et al. (2018) consider only a single data source to pretrain their models, either BooksCorpus (Radford et al., 2018), or BooksCorpus and additional Wikipedia data (Devlin et al., 2018), whereas our study ab- lates the effect of various amounts of training data as well as different data sources. 3 Two tower model Our cloze model represents"
    }
  ]
}
```

### Example 3
Input:
```
Which paper is more explicitly designed to improve factual generation, and which is more focused on pretraining?
```

Output:
```
{
  "answer": "The paper identified as P19-1598.pdf is more explicitly designed to improve factual generation, while the papers identified as D19-1539.pdf are more focused on pretraining. The evidence for this answer can be found in the following documents and pages:",
  "citations": [
    {
      "citation_id": "1",
      "document_name": "P19-1598.pdf",
      "page_number": 8,
      "quote": "e knowledge graph and can be evaluated on text without additional conditioning information, whereas the NKLM operates on a rel- atively smaller set of predeﬁned edges emanating from a single entity, and requires that entity be pro- vided as conditioning information ahead of time. This requirement precludes direct comparison be- tween NKLM and the baselines in Section 5. Data-to-text generation Our work is also related to the task of neural data-to-text generation. For a survey of early non-neural text generation meth- ods we refer the reader to Reiter and Dale (1997). Recent neural methods have been applied to gener- ating text from tables of sports statistics (Wiseman et al., 2017), lists and tables (Yang et al., 2017), and Wikipedia info-boxes (Lebret et al., 2016). The pri- mary difference between these works and ours is our motivation. These works focus on generating coherent text within a narrow domain (e.g. sports, recipes, introductory sentences), and optimize met- rics such as"
    },
    {
      "citation_id": "3",
      "document_name": "P19-1598.pdf",
      "page_number": 7,
      "quote": "GLM signiﬁcantly outper- forms all models in unknown penalized perplexity, demonstrating its ability to generate rare tokens. Fact Completion Since factual text generation is our primary objective, we evaluate the ability of language models to complete sentences with factual information. We additionally compare with the small GPT-2 (Radford et al., 2019), a language model trained on a much larger corpus of text. We select 6 popular relations from Freebase, and write a simple completion template for each, such as “X was born in ” for the birthplace relation. We AWD- LSTM GPT-2 KGLM Oracle NEL nation-capital 0 / 0 6 / 7 0 / 0 0 / 4 birthloc 0 / 9 14 / 14 94 / 95 85 / 92 birthdate 0 / 25 8 / 9 65 / 68 61 / 67 spouse 0 / 0 2 / 3 2 / 2 1 / 19 city-state 0 / 13 62 / 62 9 / 59 4 / 59 book-author 0 / 2 0 / 0 61 / 62 25 / 28 Average 0.0/8.2 15.3/15.8 38.5/47.7 29.3/44.8 Table 4: Fact Completion. Top-k accuracy (@1/@5,%) for predicting the next token for an incom- plete factual sentence. See exa"
    },
    {
      "citation_id": "4",
      "document_name": "P19-1598.pdf",
      "page_number": 8,
      "quote": ". These works focus on generating coherent text within a narrow domain (e.g. sports, recipes, introductory sentences), and optimize met- rics such as BLEU and METEOR score. Our focus instead is to use a large source of structured knowl- edge to improve language model’s ability to handle rare tokens and facts on a broad domain of topics, and our emphasis is on improving perplexity. General language modeling Also related are the recent papers proposing modiﬁcations to the AWD- LSTM that improve performance on Wikitext- 2 (Gong et al., 2018; Yang et al., 2018; Krause et al., 2018). We chose to benchmark against AWD- LSTM since these contributions are orthogonal, and many of the techniques are compatible with the KGLM. KGLM improves upon AWD-LSTM, and we expect using KGLM in conjunction with these methods will yield further improvement."
    },
    {
      "citation_id": "6",
      "document_name": "D19-1539.pdf",
      "page_number": 2,
      "quote": "016) follow a similar approach to ours by predicting the center word but their architecture is based on LSTMs and we include the center word when we actually ﬁne-tune on downstream tasks. BERT tailors pretraining to capture dependen- cies between sentences via a next sentence predic- tion task as well as by constructing training exam- ples of sentence-pairs with input markers that dis- tinguish between tokens of the two sentences. Our model is trained similarly to a classical language model since we do not adapt the training exam- ples to resemble the end task data and we do not solve a denoising task during training. Finally, BERT as well as Radford et al. (2018) consider only a single data source to pretrain their models, either BooksCorpus (Radford et al., 2018), or BooksCorpus and additional Wikipedia data (Devlin et al., 2018), whereas our study ab- lates the effect of various amounts of training data as well as different data sources. 3 Two tower model Our cloze model represents"
    }
  ]
}
```
